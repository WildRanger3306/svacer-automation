import requests
from requests import auth
from requests.models import HTTPBasicAuth
import json
from dataclasses import dataclass
import sys
import base64

def printerr(text):
    #print in stderr and exit
    print(f"{text}", file=sys.stderr, flush=True)
    exit()

@dataclass
class ProjectFilter:
    id: str
    name: str

class ProjectFilterEncoder(json.JSONEncoder):
    def default(self, o):
        return o.__dict__

@dataclass
class BranchFilter:
    id: str
    name: str

class BranchFilterEncoder(json.JSONEncoder):
    def default(self, o):
        return o.__dict__

@dataclass
class SnapshotFilter:
    id: str
    name: str

class SnapshotFilterEncoder(json.JSONEncoder):
    def default(self, o):
        return o.__dict__

@dataclass
class MarkerFilter:
    severity: str
    file: str
    checker: str
    review: str

class MarkerFilterEncoder(json.JSONEncoder):
    def default(self, o):
        return o.__dict__

@dataclass
class Filter:
    project: ProjectFilter
    branch: BranchFilter
    snapshot: SnapshotFilter
    marker: MarkerFilter

class FilterEncoder(json.JSONEncoder):
    def default(self, o):
        return o.__dict__

def CreateFilterParam(filter: Filter):
    jsoned = FilterEncoder().encode(filter)
    b64ed = base64.b64encode(jsoned.encode("utf-8"))
    return b64ed.decode("utf-8")