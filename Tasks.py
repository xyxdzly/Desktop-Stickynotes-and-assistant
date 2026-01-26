import sqlite3
import datetime
conn = sqlite3.connect("task.db")
conn.row_factory = sqlite3.Row

cursor = conn.cursor()

create_query='''CREATE TABLE IF NOT EXISTS tasks
(task text, deadline text)'''


create_queryCompleted='''CREATE TABLE IF NOT EXISTS completed
(task text, deadline text,completedDate text)'''

cursor.execute(create_queryCompleted)


def getTaskList():
    cursor.execute('SELECT * FROM tasks')

    tasks=cursor.fetchall()
    ret=[]
    for item in tasks:
        ret.append(dict(item))
    return ret


def addTask(task,deadline):
    insertquery='''INSERT INTO tasks VALUES (?,?)'''
    cursor.execute(insertquery,(task,deadline))
    conn.commit()


def deleteTask(task,date):
    try:
        insertquery='INSERT INTO completed VALUES (?,?,?)'
        cursor.execute(insertquery,(task,date,datetime.datetime.now()))
        deletequery = 'DELETE FROM tasks WHERE task=? AND deadline=?'
        cursor.execute(deletequery, (task, date))
        conn.commit()
    except:
        Exception("error when add to completed")

#test_add='''INSERT INTO tasks VALUES (?,?)'''

#cursor.execute(test_add,("这是一个很长的文本，让我试试长度变化你已急哭你已急哭你已急哭你已急哭你已急哭你已急哭你已急哭你已急哭你已急哭你已急哭你已急哭你已急哭你已急哭你已急哭你已急哭你已急哭你已急哭你已急哭你已急哭你已急哭你已急哭你已急哭你已急哭你已急哭你已急哭","2026-1-26"))
# cursor.execute(test_add,("我就试试","2026-1-26"))
#
# conn.commit()



# insertquery='INSERT INTO completed VALUES (?,?,?)'
# cursor.execute(insertquery,("我就试试2","2026-1-27",datetime.datetime.now()))
# conn.commit()
print(getTaskList())