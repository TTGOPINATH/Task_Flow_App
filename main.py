"""Main FastAPI application for TaskFlow."""
# Removed unused imports 'email' and 'name' which caused linter warnings.

from multiprocessing.dummy import connection

from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Form
from fastapi.responses import RedirectResponse

import mysql.connector
from mysql.connector import Error
from passlib.context import CryptContext
from fastapi import Cookie

app = FastAPI()

templates = Jinja2Templates(directory="frontend")
app.mount("/static", StaticFiles(directory="static"), name="static")


def get_connection():
    return mysql.connector.connect(
        host="127.0.0.1",
        user="root",
        password="0207",
        database="newdb",
    )
    
@app.middleware("http")
async def disable_cache(request, call_next):

    response = await call_next(request)

    response.headers["Cache-Control"] = (
        "no-store, no-cache, must-revalidate, max-age=0"
    )
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"

    return response


@app.get("/")
def dashboard(request: Request, user_email: str = Cookie(None)):

    if not user_email:

        return RedirectResponse("/login")

    connection = get_connection()

    cursor = connection.cursor(dictionary=True)
    cursor.execute("""
        SELECT *
        FROM projects
        WHERE Project_Status='In Progress'
        AND is_deleted=FALSE
    """)
    active_projects = cursor.fetchall()

    cursor.execute("""
        SELECT *
        FROM projects
        WHERE Project_Status='Completed'
        AND is_deleted=FALSE
    """)

    completed_projects = cursor.fetchall()
    projects = active_projects + completed_projects
    # Fetch Current User
    cursor.execute(
        """
            SELECT
                User_id,
                Username,
                Mail,
                Role
            FROM users
            WHERE Mail = %s
        """,
        (user_email,),
    )
    current_user = cursor.fetchone()
    all_tasks = []

    # Fetch Tasks Dynamically
    for project in projects:

        project_name = project["Project_name"]

        table_name = project_name.replace(" ", "_").lower() + "_tasks"

        try:

            query = f"""
                SELECT
                    Project_id,
                    Task_name,
                    Assigned_to,
                    Deadline,
                    Status
                FROM {table_name}
            """

            cursor.execute(query)

            tasks = cursor.fetchall()

            for task in tasks:

                task["Project_name"] = project_name

            all_tasks.extend(tasks)

        except:
            pass

    # Accounts
    cursor.execute("SELECT * FROM users")

    columns1 = [column[0] for column in cursor.description]

    accounts = cursor.fetchall()
    
    connection.close()

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "tasks": all_tasks,
            "projects": projects,
            "accounts": accounts,
            "columns1": columns1,
            "total_tasks": len(all_tasks),
            "completed_tasks": len(
                [task for task in all_tasks if task["Status"] == "Completed"]
            ),
            "pending_tasks": len(
                [task for task in all_tasks if task["Status"] == "Pending"]
            ),
            "in_process_tasks": len(
                [task for task in all_tasks if task["Status"] == "In Progress"]
            ),
            "total_projects": len(projects),
            "user_email": user_email,
            "current_user": current_user,
            "active_projects": active_projects,
            "completed_projects": completed_projects,
        },
    )


@app.get("/add-task-page")
def add_task_page(request: Request, user_email: str = Cookie(None)):
    if not user_email:

        return RedirectResponse("/login", status_code=303)

    return templates.TemplateResponse(request=request, name="add_task.html", context={})


# view task page
@app.get("/tasks")
def tasks_page(request: Request, user_email: str = Cookie(None)):
    if not user_email:

        return RedirectResponse("/login", status_code=303)

    connection = get_connection()

    cursor = connection.cursor(dictionary=True)
    
    pending_tasks = []
    inprogress_tasks = []
    completed_tasks = []
    
    for task in all_tasks:

        if task["Status"] == "Pending":
            pending_tasks.append(task)

        elif task["Status"] == "In Progress":
            inprogress_tasks.append(task)

        elif task["Status"] == "Completed":
            completed_tasks.append(task)
            
    cursor.execute("""
SELECT *
FROM projects
WHERE Status='Completed'
AND is_deleted=FALSE
""")

    completed_tasks = cursor.fetchall()

    # Get all projects
    cursor.execute("""
    SELECT *
    FROM projects
    WHERE is_deleted = FALSE
    """)

    projects = cursor.fetchall()

    all_tasks = []

    # Loop through every project
    for project in projects:

        project_name = project["Project_name"]

        # Create table name
        table_name = project_name.replace(" ", "_").lower() + "_tasks"

        try:

            # Fetch tasks from dynamic table
            query = f"SELECT * FROM {table_name}"

            cursor.execute(query)

            tasks = cursor.fetchall()

            # Add project name into each task
            for task in tasks:

                task["Project_name"] = project_name

                all_tasks.append(task)

        except Error as e:

            print(f"Error in {table_name}: ", e)

    connection.close()

    return templates.TemplateResponse(
        request=request, name="tasks.html", context={"tasks": all_tasks,"pending_tasks": pending_tasks,
    "inprogress_tasks": inprogress_tasks,
    "completed_tasks": completed_tasks}
    )


@app.post("/add-task")
def add_task(
    project_id: int = Form(...),
    task_name: str = Form(...),
    assigned_to: str = Form(...),
    assigned_by: str = Form(...),
    deadline: str = Form(...),
    description: str = Form(...),
    status: str = Form(...),
):

    try:

        connection = get_connection()

        cursor = connection.cursor(dictionary=True)

        # Check project exists
        cursor.execute(
            """
            SELECT Project_name
            FROM projects
            WHERE Project_id = %s
            """,
            (project_id,),
        )

        project = cursor.fetchone()

        # If project not found
        if not project:

            raise HTTPException(status_code=404, detail="Invalid Project ID")

        # Get Project Name
        project_name = project["Project_name"]

        # Convert into table name
        table_name = project_name.replace(" ", "_").lower() + "_tasks"

        # Insert task query
        query = f"""
            INSERT INTO {table_name}(

                Project_id,
                Task_name,
                Assigned_to,
                Assigned_By,
                Deadline,
                Status,
                Description

            )

            VALUES(%s,%s,%s,%s,%s,%s,%s)
        """

        values = (project_id, task_name, assigned_to, assigned_by, deadline, status, description)

        cursor.execute(query, values)

        connection.commit()

        connection.close()

        return RedirectResponse(url="/", status_code=303)

    except Error as e:

        raise HTTPException(status_code=500, detail=str(e))


# Adding Project
@app.get("/add-project-page")
def add_project_page(request: Request, user_email: str = Cookie(None)):
    if not user_email:

        return RedirectResponse("/login", status_code=303)
    return templates.TemplateResponse(
        request=request, name="add-project.html", context={}
    )


# view Project
@app.get("/projects")
def projects_page(request: Request, user_email: str = Cookie(None)):

    if not user_email:

        return RedirectResponse("/login", status_code=303)

    connection = get_connection()

    cursor = connection.cursor(dictionary=True)
    
    cursor.execute("""
SELECT *
FROM projects
WHERE Project_Status='In Progress'
AND is_deleted=FALSE
""")

    active_projects = cursor.fetchall()

    cursor.execute("""
SELECT *
FROM projects
WHERE Project_Status='Completed'
AND is_deleted=FALSE
""")

    completed_projects = cursor.fetchall()

    # Fetch all projects
    cursor.execute("""
    SELECT *
    FROM projects
    WHERE is_deleted = FALSE
    """)

    projects = cursor.fetchall()

    connection.close()

    return templates.TemplateResponse(
        request=request, name="projects.html", context={"projects": projects,"active_projects": active_projects,
        "completed_projects": completed_projects}
    )


@app.post("/add-project")
def add_project(
    request: Request,
    project_id: int = Form(...),
    project_name: str = Form(...),
    created_on: str = Form(...),
    deadline: str = Form(...),
):

    try:

        connection = get_connection()

        cursor = connection.cursor()

        # Check duplicate Project ID
        cursor.execute("SELECT * FROM projects WHERE Project_id = %s", (project_id,))

        existing_project = cursor.fetchone()

        if existing_project:

            return templates.TemplateResponse(
                "add_project.html",
                {"request": request, "error": "Project ID already exists!"},
            )

        # Insert project
        insert_query = """
            INSERT INTO projects(
                Project_id,
                Project_name,
                Created_on,
                Deadline
            )
            VALUES(%s,%s,%s,%s)
        """

        values = (project_id, project_name, created_on, deadline)

        cursor.execute(insert_query, values)

        # Dynamic Table Name
        table_name = project_name.replace(" ", "_").lower() + "_tasks"

        # Create Task Table Automatically
        create_table_query = f"""
            CREATE TABLE {table_name}(

                Project_id INT,

                Task_name VARCHAR(255),

                Assigned_to VARCHAR(255),

                Deadline DATE,

                Status VARCHAR(255),

                FOREIGN KEY(Project_id)
                REFERENCES projects(Project_id)

            )
        """

        cursor.execute(create_table_query)

        connection.commit()

        connection.close()

        return RedirectResponse(url="/", status_code=303)

    except Error as e:

        raise HTTPException(status_code=500, detail=str(e))


# Deleting Project
@app.get("/delete-project/{project_id}")
def delete_project(project_id: int):

    connection = get_connection()

    cursor = connection.cursor()

    query = """
        UPDATE projects
        SET is_deleted = TRUE
        WHERE Project_id = %s
    """

    cursor.execute(query, (project_id,))

    connection.commit()

    connection.close()

    return RedirectResponse(url="/projects", status_code=303)


# Deleting task
@app.post("/delete-task/{project_id}/{task_name}")
def delete_task(project_id: int, task_name: str):

    try:

        connection = get_connection()

        cursor = connection.cursor(dictionary=True)

        # Find project
        cursor.execute(
            """
            SELECT Project_name
            FROM projects
            WHERE Project_id = %s
            """,
            (project_id,),
        )

        project = cursor.fetchone()

        if not project:

            raise HTTPException(status_code=404, detail="Project not found")

        table_name = project["Project_name"].replace(" ", "_").lower() + "_tasks"

        # Delete task
        query = f"""
            DELETE FROM {table_name}
            WHERE Task_name = %s
        """

        cursor.execute(query, (task_name,))

        connection.commit()

        connection.close()

        return RedirectResponse(url="/", status_code=303)

    except Error as e:

        raise HTTPException(status_code=500, detail=str(e))


@app.get("/trash")
def trash_page(request: Request, user_email: str = Cookie(None)):

    if not user_email:
        return RedirectResponse("/login", status_code=303)

    connection = get_connection()

    cursor = connection.cursor(dictionary=True)

    # Fetch deleted projects
    cursor.execute("""
        SELECT *
        FROM projects
        WHERE is_deleted = TRUE
        """)

    deleted_projects = cursor.fetchall()

    connection.close()

    return templates.TemplateResponse(
        request=request,
        name="trash.html",
        context={"deleted_projects": deleted_projects},
    )


@app.get("/restore-project/{project_id}")
def restore_project(project_id: int):

    connection = get_connection()

    cursor = connection.cursor()

    query = """
        UPDATE projects
        SET is_deleted = FALSE
        WHERE Project_id = %s
    """

    cursor.execute(query, (project_id,))

    connection.commit()

    connection.close()

    return RedirectResponse(url="/trash", status_code=303)


@app.get("/permanent-delete-project/{project_id}")
def permanent_delete_project(project_id: int):

    connection = get_connection()

    cursor = connection.cursor(dictionary=True)

    # Get project name
    cursor.execute(
        """
        SELECT Project_name
        FROM projects
        WHERE Project_id = %s
        """,
        (project_id,),
    )

    project = cursor.fetchone()

    if project:

        project_name = project["Project_name"]

        table_name = project_name.replace(" ", "_").lower() + "_tasks"

        # Delete task table
        cursor.execute(f"DROP TABLE IF EXISTS {table_name}")

        # Delete project row
        cursor.execute(
            """
            DELETE FROM projects
            WHERE Project_id = %s
            """,
            (project_id,),
        )

    connection.commit()

    connection.close()

    return RedirectResponse(url="/trash", status_code=303)


# Editing Projects
@app.get("/edit-project/{project_id}")
def edit_project_page(request: Request, project_id: int):

    connection = get_connection()

    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT *
        FROM projects
        WHERE Project_id = %s
        """,
        (project_id,),
    )

    project = cursor.fetchone()

    connection.close()

    return templates.TemplateResponse(
        name="edit_project.html",
        request=request,
        context={"project": project},
    )


@app.post("/update-project/{project_id}")
def update_project(
    project_id: int,
    project_name: str = Form(...),
    created_on: str = Form(...),
    deadline: str = Form(...),
):

    try:

        connection = get_connection()

        cursor = connection.cursor()

        cursor.execute(
            """
            UPDATE projects

            SET
                Project_name = %s,
                Created_on = %s,
                Deadline = %s

            WHERE Project_id = %s
            """,
            (project_name, created_on, deadline, project_id),
        )

        connection.commit()

        connection.close()

        return RedirectResponse(url="/", status_code=303)

    except Error as e:

        raise HTTPException(status_code=500, detail=str(e))


@app.get("/edit-task/{project_id}/{task_name}")
def edit_task_page(request: Request, project_id: int, task_name: str):

    connection = get_connection()

    cursor = connection.cursor(dictionary=True)

    # Get project
    cursor.execute(
        """
        SELECT Project_name
        FROM projects
        WHERE Project_id = %s
        """,
        (project_id,),
    )

    project = cursor.fetchone()

    table_name = project["Project_name"].replace(" ", "_").lower() + "_tasks"

    query = f"""
        SELECT *
        FROM {table_name}
        WHERE Task_name = %s
    """

    cursor.execute(query, (task_name,))

    task = cursor.fetchone()

    connection.close()

    return templates.TemplateResponse(
        name="edit_task.html", request=request, context={"task": task}
    )


@app.post("/update-task/{project_id}/{old_task_name}")
def update_task(
    project_id: int,
    old_task_name: str,
    task_name: str = Form(...),
    assigned_to: str = Form(...),
    description: str = Form(...),
    deadline: str = Form(...),
    status: str = Form(...),
):

    try:

        connection = get_connection()

        cursor = connection.cursor(dictionary=True)

        # Get project
        cursor.execute(
            """
            SELECT Project_name
            FROM projects
            WHERE Project_id = %s
            """,
            (project_id,),
        )

        project = cursor.fetchone()

        table_name = project["Project_name"].replace(" ", "_").lower() + "_tasks"

        query = f"""
            UPDATE {table_name}

            SET
                Task_name = %s,
                Assigned_to = %s,
                Deadline = %s,
                Status = %s,
                Description = %s

            WHERE Task_name = %s
        """

        values = (task_name, assigned_to, deadline, status, description, old_task_name)

        cursor.execute(query, values)

        connection.commit()

        cursor.execute(
            f"""
            SELECT COUNT(*) AS pending_count
            FROM {table_name}
            WHERE Status != 'Completed'
            """
        )

        result = cursor.fetchone()

        if result["pending_count"] == 0:
            cursor.execute(
                """
                UPDATE projects
                SET Project_Status='Completed'
                WHERE Project_id=%s
                """,
                (project_id,)
            )
        else:
            cursor.execute(
                """
                UPDATE projects
                SET Project_Status='In Progress'
                WHERE Project_id=%s
                """,
                (project_id,)
            )

        connection.commit()
        connection.close()

        return RedirectResponse(url="/", status_code=303)

    except Error as e:

        raise HTTPException(status_code=500, detail=str(e))


@app.get("/project-tasks/{project_id}")
def project_tasks(request: Request, project_id: int):

    connection = get_connection()

    cursor = connection.cursor(dictionary=True)

    # Get project details
    cursor.execute(
        """
        SELECT *
        FROM projects
        WHERE Project_id = %s
        """,
        (project_id,),
    )

    project = cursor.fetchone()

    if not project:

        connection.close()

        raise HTTPException(status_code=404, detail="Project not found")

    # Create dynamic table name
    table_name = project["Project_name"].replace(" ", "_").lower() + "_tasks"

    try:

        # Fetch tasks
        query = f"""
            SELECT *
            FROM {table_name}
        """

        cursor.execute(query)

        tasks = cursor.fetchall()

    except Error as e:

        tasks = []

        print(e)

    connection.close()

    return templates.TemplateResponse(
        request=request,
        name="project_tasks.html",
        context={"project": project, "tasks": tasks},
    )


@app.get("/login")
def login_page(request: Request , user_email: str = Cookie(None)):
    if user_email:
        return RedirectResponse("/", status_code=303)
    return templates.TemplateResponse(request=request, name="login.html", context={})



@app.get("/register")
def register_page(request: Request, user_email: str = Cookie(None)):

    if user_email:
        return RedirectResponse("/", status_code=303)

    return templates.TemplateResponse(request=request, name="register.html", context={})


@app.post("/register")
def register_user(
    request: Request,
    user_id: int = Form(...),
    username: str = Form(...),
    user_email: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
    role: str = Form(...),
):

    if password != confirm_password:

        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={"error": "Passwords do not match"},
        )

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    # Check Email Exists

    cursor.execute(
        """
        SELECT *
        FROM users
        WHERE Mail=%s
        """,
        (user_email,),
    )

    existing_user = cursor.fetchone()

    if existing_user:

        connection.close()

        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={"error": "Email already registered"},
        )

    # Hash Password

    hashed_password = pwd_context.hash(password)

    cursor.execute(
        """
        INSERT INTO users(
            User_id,
            Username,
            Mail,
            Password,
            role
        )

        VALUES(%s,%s,%s,%s,%s)
        """,
        (user_id, username, user_email, hashed_password, role),
    )

    connection.commit()
    connection.close()

    return RedirectResponse(url="/login", status_code=303)


# Hashing Passwords
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")


@app.post("/login")
def login(
    user_email: str = Form(...),
    password: str = Form(...)
):

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT *
        FROM users
        WHERE Mail=%s
        """,
        (user_email,)
    )

    user = cursor.fetchone()

    connection.close()

    if not user:
        return HTTPException(
            status_code=401,
            detail="Invalid Email"
        )

    if not pwd_context.verify(
        password,
        user["Password"]
    ):
        return HTTPException(
            status_code=401,
            detail="Invalid Password"
        )

    response = RedirectResponse(
        url="/",
        status_code=303
    )

    response.set_cookie(
        key="user_email",
        value=user["Mail"],
        httponly=True,
        max_age=86400
    )

    return response

def get_current_user(user_email: str = Cookie(None)):

    if not user_email:

        return None

    return user_email

@app.get("/logout")
def logout():

    response = RedirectResponse(
        url="/login",
        status_code=303
    )

    response.delete_cookie("user_email")

    return response
