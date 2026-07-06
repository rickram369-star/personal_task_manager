
### Author: Doodnauth Ramlakhan
# Date: 2026/7/5
# Description: Personal Task and Project Manager
### Tier Level: Base and Intermediate Level

import sqlite3
import csv


class TaskManager:
    """This class handles tasks and projects using SQLite."""

    def __init__(self, db_file):
        try:
            self.conn = sqlite3.connect(db_file)
            self.conn.execute("PRAGMA foreign_keys = ON")
            self._setup_tables()
        except sqlite3.Error as e:
            print("Database connection error:", e)
            raise

    def _setup_tables(self):
        """Creates the tasks and projects tables."""
        try:
            cursor = self.conn.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS projects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    description TEXT,
                    status TEXT DEFAULT 'Active',
                    due_date TEXT
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT,
                    priority TEXT DEFAULT 'Medium',
                    status TEXT DEFAULT 'Pending',
                    due_date TEXT,
                    project_id INTEGER
                )
            """)

            self.conn.commit()

        except sqlite3.Error as e:
            print("Error creating tables:", e)

    def add_project(self, name, description, due_date):
        """Adds a new project."""
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT INTO projects (name, description, due_date)
                VALUES (?, ?, ?)
            """, (name, description, due_date))

            self.conn.commit()
            return cursor.lastrowid

        except sqlite3.Error as e:
            print("Error adding project:", e)
            return None

    def get_all_projects(self):
        """Returns all projects."""
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT * FROM projects ORDER BY name")
            return cursor.fetchall()

        except sqlite3.Error as e:
            print("Error getting projects:", e)
            return []

    def add_task(self, title, description, priority, due_date, project_id=None):
        """Adds a new task."""
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT INTO tasks 
                (title, description, priority, status, due_date, project_id)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (title, description, priority, "Pending", due_date, project_id))

            self.conn.commit()
            return cursor.lastrowid

        except sqlite3.Error as e:
            print("Error adding task:", e)
            return None

    def get_all_tasks(self):
        """Returns all tasks."""
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT * FROM tasks ORDER BY priority, due_date")
            return cursor.fetchall()

        except sqlite3.Error as e:
            print("Error getting tasks:", e)
            return []

    def get_tasks_by_status(self, status):
        """Returns tasks by status."""
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT * FROM tasks
                WHERE status = ?
                ORDER BY priority
            """, (status,))
            return cursor.fetchall()

        except sqlite3.Error as e:
            print("Error getting tasks by status:", e)
            return []

    def get_project_tasks(self, project_id):
        """Returns tasks for one project."""
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT * FROM tasks
                WHERE project_id = ?
                ORDER BY priority, due_date
            """, (project_id,))
            return cursor.fetchall()

        except sqlite3.Error as e:
            print("Error getting project tasks:", e)
            return []

    def get_tasks_with_project_name(self):
        """Returns tasks with project names using LEFT JOIN."""
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT t.id, t.title, t.priority, t.status, t.due_date, p.name
                FROM tasks t
                LEFT JOIN projects p ON t.project_id = p.id
                ORDER BY t.priority, t.due_date
            """)
            return cursor.fetchall()

        except sqlite3.Error as e:
            print("Error getting tasks with projects:", e)
            return []

    def get_project_summary(self, project_id):
        """Counts tasks by status for one project."""
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT status, COUNT(*)
                FROM tasks
                WHERE project_id = ?
                GROUP BY status
            """, (project_id,))
            return cursor.fetchall()

        except sqlite3.Error as e:
            print("Error getting project summary:", e)
            return []

    def search_tasks(self, keyword):
        """Searches tasks by title or description."""
        try:
            cursor = self.conn.cursor()
            pattern = "%" + keyword + "%"
            cursor.execute("""
                SELECT * FROM tasks
                WHERE title LIKE ? OR description LIKE ?
            """, (pattern, pattern))
            return cursor.fetchall()

        except sqlite3.Error as e:
            print("Error searching tasks:", e)
            return []

    def update_task_status(self, task_id, new_status):
        """Updates the status of a task."""
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                UPDATE tasks
                SET status = ?
                WHERE id = ?
            """, (new_status, task_id))

            self.conn.commit()
            return cursor.rowcount > 0

        except sqlite3.Error as e:
            print("Error updating task:", e)
            return False

    def delete_task(self, task_id):
        """Deletes a task."""
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                DELETE FROM tasks
                WHERE id = ?
            """, (task_id,))

            self.conn.commit()
            return cursor.rowcount > 0

        except sqlite3.Error as e:
            print("Error deleting task:", e)
            return False

    def export_to_csv(self, filename):
        """Exports task data to a CSV file."""
        try:
            rows = self.get_tasks_with_project_name()

            with open(filename, "w", newline="") as file:
                writer = csv.writer(file)

                writer.writerow(["ID", "Title", "Priority", "Status", "Due Date", "Project"])

                for row in rows:
                    row = list(row)

                    if row[5] is None:
                        row[5] = "(No Project)"

                    writer.writerow(row)

            return len(rows)

        except IOError as e:
            print("File error:", e)
            return 0

        except sqlite3.Error as e:
            print("Database export error:", e)
            return 0

    def close(self):
        """Closes the database connection."""
        self.conn.close()


def display_tasks(tasks):
    """Displays normal task rows in a neat table."""
    if len(tasks) == 0:
        print("No tasks found.")
        return

    print(f"{'ID':<5}{'Title':<27}{'Priority':<10}{'Status':<15}{'Due Date':<12}")
    print("-" * 69)

    for task in tasks:
        task_id = task[0]
        title = task[1][:25]
        priority = task[3]
        status = task[4]
        due_date = task[5]

        print(f"{task_id:<5}{title:<27}{priority:<10}{status:<15}{due_date:<12}")


def display_tasks_with_projects(tasks):
    """Displays task rows that include project names."""
    if len(tasks) == 0:
        print("No tasks found.")
        return

    print(f"{'ID':<5}{'Title':<27}{'Priority':<10}{'Status':<15}{'Due Date':<12}{'Project':<20}")
    print("-" * 89)

    for task in tasks:
        task_id = task[0]
        title = task[1][:25]
        priority = task[2]
        status = task[3]
        due_date = task[4]
        project = task[5]

        if project is None:
            project = "(No Project)"

        print(f"{task_id:<5}{title:<27}{priority:<10}{status:<15}{due_date:<12}{project:<20}")


def main():
    try:
        tm = TaskManager("tasks.db")
    except sqlite3.Error:
        print("Program stopped because database could not be opened.")
        return

    # Add projects
    project1 = tm.add_project(
        "Research Paper",
        "Work for final research paper",
        "2025-12-10"
    )

    project2 = tm.add_project(
        "Job Search",
        "Tasks related to applying for jobs",
        "2025-12-20"
    )

    print("Project added with ID:", project1)
    print("Project added with ID:", project2)

    # Add tasks
    task1 = tm.add_task("Write project proposal", "Prepare the first draft", "High", "2025-11-20", project1)
    task2 = tm.add_task("Find three sources", "Search for research articles", "Medium", "2025-11-25", project1)
    task3 = tm.add_task("Create reference list", "Use APA format", "Medium", "2025-11-28", project1)

    task4 = tm.add_task("Update resume", "Add recent experience", "Low", "2025-12-01", project2)
    task5 = tm.add_task("Apply for internship", "Send application online", "High", "2025-12-05", project2)

    task6 = tm.add_task("Read chapter 4", "Read database chapter", "Low", "2025-11-18")

    print("Task added with ID:", task1)
    print("Task added with ID:", task2)
    print("Task added with ID:", task3)
    print("Task added with ID:", task4)
    print("Task added with ID:", task5)
    print("Task added with ID:", task6)

    print("\n=== All Tasks with Project ===")
    display_tasks_with_projects(tm.get_tasks_with_project_name())

    print("\n=== Pending Tasks ===")
    display_tasks(tm.get_tasks_by_status("Pending"))

    print("\n=== Updating One Task ===")
    updated = tm.update_task_status(task1, "In Progress")
    print("Status updated:", updated)

    print("\n=== Deleting One Task ===")
    deleted = tm.delete_task(task6)
    print("Task deleted:", deleted)

    print("\n=== Final Task List ===")
    display_tasks_with_projects(tm.get_tasks_with_project_name())

    print("\n=== Project Summary ===")
    summary = tm.get_project_summary(project1)

    if len(summary) == 0:
        print("No project summary found.")
    else:
        for status, count in summary:
            print(status, ":", count)

    print("\n=== Search Results for 'research' ===")
    results = tm.search_tasks("research")
    display_tasks(results)

    print("\n=== Exporting to CSV ===")
    rows_written = tm.export_to_csv("tasks_export.csv")
    print("Rows written to CSV:", rows_written)

    tm.close()


main()