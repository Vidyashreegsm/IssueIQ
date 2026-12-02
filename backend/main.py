from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import sqlite3, re
from datetime import datetime

DB='issueiq.db'
app=FastAPI(title='IssueIQ API', version='1.0.0')
app.add_middleware(CORSMiddleware, allow_origins=['http://localhost:5173'], allow_credentials=True, allow_methods=['*'], allow_headers=['*'])

class IssueIn(BaseModel):
    title: str = Field(min_length=3, max_length=120)
    description: str = Field(min_length=8, max_length=2000)
    category: str = 'Other'
    location: str = Field(min_length=2, max_length=180)

class StatusIn(BaseModel):
    status: str

CATEGORIES=['Roads','Sanitation','Water','Electricity','Public Safety','Other']
STATUSES=['Reported','In Progress','Resolved']

def conn():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c

def classify(text):
    t=text.lower()
    mapping={'Roads':['pothole','road','crack','pavement'],'Sanitation':['garbage','waste','trash','dump','overflow'],'Water':['leak','water','pipe','drain'],'Electricity':['streetlight','light','power','electric'],'Public Safety':['danger','unsafe','accident','exposed wire']}
    cat=next((k for k,words in mapping.items() if any(w in t for w in words)),'Other')
    urgent=any(w in t for w in ['urgent','danger','accident','exposed wire','blocked','flood','fire'])
    priority='High' if urgent else ('Medium' if cat!='Other' else 'Low')
    return cat,priority

@app.on_event('startup')
def init():
    with conn() as c:
        c.execute('''CREATE TABLE IF NOT EXISTS issues(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT,description TEXT,category TEXT,location TEXT,priority TEXT,status TEXT,created_at TEXT)''')
        if c.execute('select count(*) from issues').fetchone()[0]==0:
            samples=[('Deep pothole on main road','Large pothole near the bus stop causing traffic and accident risk.','Roads','MG Road'),('Garbage bin overflowing','Waste has been overflowing for two days.','Sanitation','Park Street'),('Streetlight not working','Streetlight is off at night near the crossing.','Electricity','Lake View'),('Water pipe leakage','Continuous water leak on the footpath.','Water','2nd Cross')]
            for title,desc,cat,loc in samples:
                _,p=classify(desc); c.execute('insert into issues values(NULL,?,?,?,?,?,?,?)',(title,desc,cat,loc,p,'Reported',datetime.now().isoformat(timespec='minutes')))

@app.get('/api/health')
def health(): return {'status':'ok','service':'IssueIQ API'}
@app.get('/api/issues')
def list_issues():
    with conn() as c: return [dict(x) for x in c.execute('select * from issues order by id desc')]
@app.post('/api/issues')
def create_issue(issue:IssueIn):
    inferred,priority=classify(issue.title+' '+issue.description)
    category=issue.category if issue.category in CATEGORIES else inferred
    with conn() as c:
        cur=c.execute('insert into issues(title,description,category,location,priority,status,created_at) values(?,?,?,?,?,?,?)',(issue.title,issue.description,category,issue.location,priority,'Reported',datetime.now().isoformat(timespec='minutes')))
        row=c.execute('select * from issues where id=?',(cur.lastrowid,)).fetchone(); return dict(row)
@app.patch('/api/issues/{issue_id}/status')
def update_status(issue_id:int, data:StatusIn):
    if data.status not in STATUSES: raise HTTPException(400,'Invalid status')
    with conn() as c:
        cur=c.execute('update issues set status=? where id=?',(data.status,issue_id))
        if not cur.rowcount: raise HTTPException(404,'Issue not found')
        return dict(c.execute('select * from issues where id=?',(issue_id,)).fetchone())
@app.delete('/api/issues/{issue_id}')
def delete_issue(issue_id:int):
    with conn() as c:
        cur=c.execute('delete from issues where id=?',(issue_id,))
        if not cur.rowcount: raise HTTPException(404,'Issue not found')
        return {'deleted':True}
@app.get('/api/stats')
def stats():
    with conn() as c:
        rows=[dict(r) for r in c.execute('select category,status,priority from issues')]
    return {'total':len(rows),'open':sum(r['status']!='Resolved' for r in rows),'resolved':sum(r['status']=='Resolved' for r in rows),'high':sum(r['priority']=='High' and r['status']!='Resolved' for r in rows),'categories':{k:sum(r['category']==k for r in rows) for k in CATEGORIES},'statuses':{k:sum(r['status']==k for r in rows) for k in STATUSES}}
