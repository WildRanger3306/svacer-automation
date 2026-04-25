как опытный архитектор проанализируй отчет анализатора по поиску уязвимостей
в папке markers/zstd/*

для маркеров  которые еще не обработаны, т.е.  нет файла .analyzed 

исходный код проекта находится в zstd
сделай вывод о правильности разметки
* Confirmed
* Won`t fix
* False Positive
* Unclear

Детальный  разбор и отчет  сохрани в папку маркера в файл analysis.md


Также подготовь краткий отчет в формате json в папке каждого маркера
* marker_id - ID маркера
* status - 
    ** Confirmed
    ** Won`t fix
    ** False Positive
    ** Unclear
* action
    ** Undecided
    ** Fix required
    ** Ignore
* Сomment - Краткое  описание причины почему выбран такой такой Status и Action 

Отчет напиши по русски

После анализа и отчета создай файл .analyzed
