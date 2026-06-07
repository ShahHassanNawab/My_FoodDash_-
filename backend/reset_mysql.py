"""
reset_mysql.py
--------------
Run this script to reset your MySQL root password.
Usage: python reset_mysql.py
"""

import subprocess
import os
import time

MYSQL_BIN = r"C:\Program Files\MySQL\MySQL Server 8.0\bin"
MYSQLD    = os.path.join(MYSQL_BIN, "mysqld.exe")
MYSQL     = os.path.join(MYSQL_BIN, "mysql.exe")
NEW_PASS  = "root123"

# Step 1: Stop MySQL service
print("Step 1: Stopping MySQL service...")
subprocess.run(["net", "stop", "MySQL80"], capture_output=True)
time.sleep(2)

# Step 2: Write the reset SQL to a temp file
reset_file = r"C:\mysql_reset_temp.sql"
with open(reset_file, "w") as f:
    f.write(f"ALTER USER 'root'@'localhost' IDENTIFIED BY '{NEW_PASS}';\n")
    f.write("FLUSH PRIVILEGES;\n")
print(f"Step 2: Reset file created at {reset_file}")

# Step 3: Start mysqld with --init-file in background
print("Step 3: Starting MySQL in reset mode (wait 10 seconds)...")
proc = subprocess.Popen(
    [MYSQLD, f"--init-file={reset_file}", "--console"],
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL
)
time.sleep(10)

# Step 4: Kill the temporary mysqld process
print("Step 4: Stopping reset mode...")
proc.terminate()
time.sleep(3)
subprocess.run(["taskkill", "/F", "/IM", "mysqld.exe"], capture_output=True)
time.sleep(2)

# Step 5: Start MySQL normally
print("Step 5: Starting MySQL normally...")
result = subprocess.run(["net", "start", "MySQL80"], capture_output=True, text=True)
print(result.stdout.strip())
time.sleep(3)

# Step 6: Test the new password
print(f"Step 6: Testing new password '{NEW_PASS}'...")
test = subprocess.run(
    [MYSQL, "-u", "root", f"-p{NEW_PASS}", "-e", "SHOW DATABASES;"],
    capture_output=True, text=True
)

if "Database" in test.stdout or "fooddash" in test.stdout:
    print("\n✅ SUCCESS! Password reset to: root123")
    print("Databases found:")
    print(test.stdout)

    # Clean up temp file
    os.remove(reset_file)

    # Update .env file
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    with open(env_path, "r") as f:
        content = f.read()
    # Replace any DB_PASSWORD line
    import re
    content = re.sub(r"DB_PASSWORD=.*", f"DB_PASSWORD={NEW_PASS}", content)
    with open(env_path, "w") as f:
        f.write(content)
    print(f"\n✅ .env file updated with DB_PASSWORD={NEW_PASS}")
    print("\n👉 Now run: python app.py")

else:
    print("\n❌ Still failed. Error:")
    print(test.stderr)
    print("\nTry opening MySQL Workbench and check your saved connection password.")
