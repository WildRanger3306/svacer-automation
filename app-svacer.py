from filters import *
from svacer import *
import json
import os

host = "https://svacer-demo.ispras.ru" # Removed trailing slash to avoid // in URL

login="admin"
password="admin"

MARKERS_DIR = "markers"

def get_projects():
    cl = SvacerClient(host=host, user=login, password=password)
    # Using empty filters for now to see everything
    f = Filter(
        project=ProjectFilter(id="", name="*"),
        branch=BranchFilter(id="", name=""),
        snapshot=SnapshotFilter(id="", name=""),
        marker=MarkerFilter(severity="", file="", checker="", review="")
    )
    param = CreateFilterParam(f)
    resp = cl.get(f"/api/public/projects?filters={param}")
    return resp.json()

def get_branches(pr_id):
    cl = SvacerClient(host=host, user=login, password=password)
    f = Filter(
        project=ProjectFilter(id=pr_id, name=""),
        branch=BranchFilter(id="", name="*"),
        snapshot=SnapshotFilter(id="", name=""),
        marker=MarkerFilter(severity="", file="", checker="", review="")
    )
    param = CreateFilterParam(f)
    resp = cl.get(f"/api/public/projects?filters={param}")
    return resp.json()

def get_snapshots(pr_id, br_id):
    cl = SvacerClient(host=host, user=login, password=password)
    f = Filter(
        project=ProjectFilter(id=pr_id, name=""),
        branch=BranchFilter(id=br_id, name=""),
        snapshot=SnapshotFilter(id="", name="*"),
        marker=MarkerFilter(severity="*", file="", checker="", review="")
    )
    param = CreateFilterParam(f)
    resp=cl.get(f"/api/public/projects/{pr_id}/branch/{br_id}/snapshots?filters={param}")
    return resp.json()


def get_markers(pr_id, br_id, snap_id, severity="Critical"):
    cl = SvacerClient(host=host, user=login, password=password)
    f = Filter(
        project=ProjectFilter(id=pr_id, name=""),
        branch=BranchFilter(id=br_id, name=""),
        snapshot=SnapshotFilter(id="", name="*"),
        marker=MarkerFilter(severity=severity, file="", checker="", review="")
    )
    param = CreateFilterParam(f)
    resp=cl.get(f"/api/public/projects/{pr_id}/branch/{br_id}/snapshots/{snap_id}/fullmarkers?traces=true&checker_info=true&review_history=false&comment_history=false&filters={param}")
    return resp.json()

def save_markers(project_name, branch_name, snapshot_name, markers):
    # Sanitize names to be safe for filesystem
    def sanitize(name):
        return "".join([c if c.isalnum() or c in "-_." else "_" for c in name])

    base_dir = os.path.join(
        MARKERS_DIR,
        sanitize(project_name),
        sanitize(branch_name),
        sanitize(snapshot_name)
    )

    # Save each marker into its own directory: {base_dir}/{marker_id}/marker.json
    for marker in markers:
        marker_id = marker.get('id', 'unknown')
        marker_dir = os.path.join(base_dir, marker_id)
        os.makedirs(marker_dir, exist_ok=True)
        file_path = os.path.join(marker_dir, "marker.json")
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(marker, f, indent=2, ensure_ascii=False)
        print(f"Saved marker {marker_id} to {file_path}")

def add_review(marker_id, status, action, comment):
    cl = SvacerClient(host=host, user=login, password=password)
    payload = {
        "markers": [marker_id],
        "comment": comment,
        "review": {
            "status": status,
            "action": action
        }
    }
    resp = cl.post("/api/public/review", json=payload)
    return resp.json()

def send_reviews_from_dir(root):
    """
    Рекурсивно обходит все каталоги начиная с root.
    - Если в каталоге есть файл .reported — пропускает его.
    - Если есть report.json — читает и отправляет ревью через add_review().
    - После успешной отправки создаёт файл .reported.
    """
    for dirpath, dirnames, filenames in os.walk(root):
        # Пропускаем каталоги, которые уже обработаны
        if ".reported" in filenames:
            print(f"[SKIP] Already reported: {dirpath}")
            continue

        if "report.json" in filenames:
            report_path = os.path.join(dirpath, "report.json")
            try:
                with open(report_path, "r", encoding="utf-8") as f:
                    report = json.load(f)

                marker_id = report["marker_id"]
                status    = report["status"]
                action    = report["action"]
                comment   = report["comment"]

                print(f"[SEND] {marker_id} | {status} | {action}")
                result = add_review(marker_id, status, action, comment)
                print(f"       → {result}")

                # Проверяем, не вернул ли сервер ошибку
                is_error = False
                if isinstance(result, dict):
                    if "error" in result or result.get("status") in ("error", "fail", "failed"):
                        is_error = True
                        print(f"       ✗ Server error — .reported NOT created")

                if not is_error:
                    # Помечаем как отправленный только при успехе
                    reported_path = os.path.join(dirpath, ".reported")
                    with open(reported_path, "w", encoding="utf-8") as f:
                        f.write("")
                    print(f"       ✓ Created .reported in {dirpath}")

            except Exception as e:
                print(f"[ERROR] {dirpath}: {e}")


def select_from_list(items, item_name, display_key=None, sub_key=None):
    if not items:
        print(f"No {item_name}s found.")
        return None
    
    print(f"\nAvailable {item_name}s:")
    for i, item in enumerate(items):
        target = item[sub_key] if sub_key else item
        name = target[display_key] if display_key else target.get('name', 'N/A')
        item_id = target.get('id', 'N/A')
        print(f"[{i}] {name} (ID: {item_id})")
    
    while True:
        try:
            raw_choice = input(f"Select {item_name} by index (or 'q' to quit): ")
            if raw_choice.lower() == 'q':
                return None
            choice = int(raw_choice)
            if 0 <= choice < len(items):
                return items[choice]
            else:
                print(f"Invalid index. Please choose between 0 and {len(items)-1}.")
        except ValueError:
            print("Please enter a valid number or 'q'.")

def menu_download_markers():
    """Меню: Скачать маркеры"""
    # Шаг 1: выбор проекта
    print("\n[Скачать маркеры] Загружаю список проектов...")
    projects = get_projects()
    selected_item = select_from_list(projects, "проект", sub_key="project")
    if not selected_item:
        return
    selected_project = selected_item['project']
    print(f"  Проект: {selected_project['name']} (ID: {selected_project['id']})")

    # Шаг 2: выбор ветки
    branches = selected_item.get('branches', [])
    selected_branch = select_from_list(branches, "ветку")
    if not selected_branch:
        return
    print(f"  Ветка: {selected_branch['name']} (ID: {selected_branch['id']})")

    # Шаг 3: выбор снапшота
    print("\n  Загружаю список снапшотов...")
    snapshots = get_snapshots(selected_project['id'], selected_branch['id'])
    selected_snapshot = select_from_list(snapshots, "снапшот")
    if not selected_snapshot:
        return
    print(f"  Снапшот: {selected_snapshot['name']} (ID: {selected_snapshot['id']})")

    # Шаг 4: выбор Severity
    severities = ["Critical", "Major", "Normal", "Minor", "Undefined"]
    print("\n  Доступные уровни серьёзности:")
    for i, s in enumerate(severities):
        print(f"    [{i}] {s}")
    while True:
        raw = input("  Выберите Severity по индексу (или 'q' для отмены): ")
        if raw.lower() == 'q':
            return
        try:
            idx = int(raw)
            if 0 <= idx < len(severities):
                selected_severity = severities[idx]
                break
            print(f"  Введите число от 0 до {len(severities)-1}.")
        except ValueError:
            print("  Введите корректное число.")
    print(f"  Severity: {selected_severity}")

    # Загрузка маркеров
    print("\n  Загружаю маркеры (это может занять время)...")
    markers = get_markers(selected_project['id'], selected_branch['id'], selected_snapshot['id'], selected_severity)
    save_markers(selected_project['name'], selected_branch['name'], selected_snapshot['name'], markers)


def menu_analyze():
    """Меню: Провести анализ"""
    print("\n[Анализ] Раздел в разработке.")


def menu_upload_reports():
    """Меню: Загрузить отчёты"""
    path = input("\n[Загрузить отчёты] Введите путь к папке с отчётами: ").strip()
    if not path:
        print("  Путь не указан. Отмена.")
        return
    if not os.path.isdir(path):
        print(f"  Папка не найдена: {path}")
        return
    send_reviews_from_dir(path)


if __name__ == "__main__":
    MENU_ITEMS = [
        ("Скачать маркеры",  menu_download_markers),
        ("Провести анализ",  menu_analyze),
        ("Загрузить отчёты", menu_upload_reports),
    ]

    while True:
        print("\n" + "="*40)
        print("  Главное меню")
        print("="*40)
        for i, (label, _) in enumerate(MENU_ITEMS):
            print(f"  [{i}] {label}")
        print("  [q] Выход")

        raw = input("\nВыберите режим: ").strip()
        if raw.lower() == 'q':
            print("Выход.")
            break
        try:
            idx = int(raw)
            if 0 <= idx < len(MENU_ITEMS):
                MENU_ITEMS[idx][1]()
            else:
                print(f"Введите число от 0 до {len(MENU_ITEMS)-1}.")
        except ValueError:
            print("Введите корректное число или 'q'.")

