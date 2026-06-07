"""
reset_mysql2.py
---------------
MySQL 8.0 password reset using --skip-grant-tables method.
Run as Administrator: python reset_mysql2.py
"""

import subprocess
import time
import os
import re

MYSQL_BIN = r"C:\Program Files\MySQL\MySQL Server 8.0\bin"
MYSQLD    = os.path.join(MYSQL_BIN, "mysqld.exe")
MYSQL     = os.path.join(MYSQL_BIN, "mysql.exe")
NEW_PASS  = "root123"

print("=" * 50)
print("MySQL 8.0 Password Reset Tool")
print("=" * 50)

# Step 1: Stop MySQL service
print("\n[1/6] Stopping MySQL80 service...")
r = subprocess.run(["net", "stop", "MySQL80"], capture_output=True, text=True)
print("     ", r.stdout.strip() or r.stderr.strip())
time.sleep(3)

# Step 2: Start mysqld with skip-grant-tables (background)
print("\n[2/6] Starting MySQL in no-auth mode...")
proc = subprocess.Popen(
    [MYSQLD, "--skip-grant-tables", "--skip-networking=0"],
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL
)
print("      Waiting 12 seconds for MySQL to be ready...")
time.sleep(12)

# Step 3: Connect with no password and reset
print("\n[3/6] Connecting and resetting password...")

# With skip-grant-tables in MySQL 8.0, we must FLUSH PRIVILEGES first
# then use ALTER USER
sql_commands = (
    "FLUSH PRIVILEGES; "
    f"ALTER USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password BY '{NEW_PASS}'; "
    "FLUSH PRIVILEGES;"
)

result = subprocess.run(
    [MYSQL, "-u", "root", "--connect-timeout=10", "-e", sql_commands],
    capture_output=True, text=True
)

if result.returncode == 0:
    print("      Password reset command executed successfully.")
else:
    print("      First attempt output:", result.stderr.strip())
    # Try alternative: caching_sha2_password plugin
    print("      Trying alternative auth plugin...")
    sql_commands2 = (
        "FLUSH PRIVILEGES; "
        f"ALTER USER 'root'@'localhost' IDENTIFIED BY '{NEW_PASS}'; "
        "FLUSH PRIVILEGES;"
    )
    result2 = subprocess.run(
        [MYSQL, "-u", "root", "--connect-timeout=10", "-e", sql_commands2],
        capture_output=True, text=True
    )
    print("      Alt attempt:", result2.stderr.strip() or "done")

# Step 4: Kill the no-auth mysqld
print("\n[4/6] Stopping no-auth MySQL...")
proc.terminate()
time.sleep(2)
subprocess.run(["taskkill", "/F", "/IM", "mysqld.exe"],
               capture_output=True)
time.sleep(3)

# Step 5: Start MySQL service normally
print("\n[5/6] Starting MySQL80 service normally...")
r = subprocess.run(["net", "start", "MySQL80"], capture_output=True, text=True)
print("     ", r.stdout.strip())
time.sleep(4)

# Step 6: Test new password
print(f"\n[6/6] Testing password '{NEW_PASS}'...")
test = subprocess.run(
    [MYSQL, "-u", "root", f"-p{NEW_PASS}",
     "--connect-timeout=5", "-e", "SHOW DATABASES;"],
    capture_output=True, text=True
)

if test.returncode == 0 and "Database" in test.stdout:
    print("\n" + "=" * 50)
    print("  SUCCESS! Password is now: root123")
    print("=" * 50)
    print(test.stdout)

    # Auto-update .env
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if os.path.exists(env_path):
        with open(env_path, "r") as f:
            content = f.read()
        content = re.sub(r"DB_PASSWORD=.*", f"DB_PASSWORD={NEW_PASS}", content)
        with open(env_path, "w") as f:
            f.write(content)
        print(f"  .env updated: DB_PASSWORD={NEW_PASS}")

    print("\n  Now run:  python app.py")
    print("  Then test: http://127.0.0.1:5000/api/users\n")

else:
    print("\n" + "=" * 50)
    print("  FAILED. Error:", test.stderr.strip())
    print("=" * 50)
    print("""
  Manual fix needed:
  1. Open MySQL Workbench
  2. Go to: Edit > Preferences > (or check saved connections)
  3. Try connecting with passwords: root, admin, 1234, mysql
  4. Once you find it, tell me and I'll update .env for you.
""")
