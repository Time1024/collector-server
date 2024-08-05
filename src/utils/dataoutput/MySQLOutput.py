import csv
import datetime
import json
import os
import sys
import pymysql

class myMySQL:
    def __init__(self, config_file="mysql_config.json"):
        # 读取配置文件
        try:
            if sys.platform == "darwin":
                if config_file.find("./") >= 0:
                    config_file = config_file.replace("./", "")
                config_file = os.path.expanduser(
                    "~/Library/Application Support/EasySpider/" + config_file)
            print("MySQL config file path: ", config_file)
            with open(config_file, 'r') as f:
                config = json.load(f)
                self.host = config["host"]
                self.port = config["port"]
                self.username = config["username"]
                self.password = config["password"]
                self.db = config["database"]
        except Exception as e:
            print("读取配置文件失败，请检查配置文件： " +config_file +"是否存在，或配置信息是否有误。")
            print("Failed to read configuration file, please check if the configuration file: " +
                  config_file +" exists, or if the configuration information is incorrect.")
            print(e)
        self.connect()

    def connect(self):
        try:
            self.conn = pymysql.connect(
                host=self.host, port=self.port, user=self.username, passwd=self.password, db=self.db)
            print("成功连接到数据库。")
            print("Successfully connected to the database.")
        except:
            print("连接数据库失败，请检查配置文件是否正确。")
            print(
                "Failed to connect to the database, please check if the configuration file is correct.")
            sys.exit()

    def create_table(self, table_name, parameters, remove_if_exists=False):
        self.table_name = table_name
        self.field_sql = "("
        self.cursor = self.conn.cursor()
        # 检查表是否存在
        self.cursor.execute(f"SHOW TABLES LIKE '{table_name}'")
        result = self.cursor.fetchone()
        # 如果表存在，删除它
        if result and remove_if_exists:
            self.cursor.execute(f"DROP TABLE {table_name}")
            result = None
            print(f'数据表 {table_name} 已存在，已删除。')

        sql = "CREATE TABLE " + table_name + \
              " (_id INT AUTO_INCREMENT PRIMARY KEY, "
        for item in parameters:
            try:
                recordASField = item["recordASField"]
            except:
                item["recordASField"] = True
            if item["recordASField"]:
                name = item['name']
                if item['type'] == 'int':
                    sql += f"{name} INT, "
                elif item['type'] == 'double':
                    sql += f"{name} DOUBLE, "
                elif item['type'] == 'text':
                    sql += f"{name} TEXT, "
                elif item['type'] == 'mediumText':
                    sql += f"{name} MEDIUMTEXT, "
                elif item['type'] == 'longText':
                    sql += f"{name} LONGTEXT, "
                elif item['type'] == 'datetime':
                    sql += f"{name} DATETIME, "
                elif item['type'] == 'date':
                    sql += f"{name} DATE, "
                elif item['type'] == 'time':
                    sql += f"{name} TIME, "
                elif item['type'] == 'varchar':
                    sql += f"{name} VARCHAR(255), "
                elif item['type'] == 'bigInt':
                    sql += f"{name} BIGINT, "
                self.field_sql += f"{name}, "
        # 移除最后的逗号并添加闭合的括号
        sql = sql.rstrip(', ') + ")"
        self.field_sql = self.field_sql.rstrip(', ') + ")"

        # 如果表不存在，创建它
        if not result:
            # 执行SQL命令
            self.cursor.execute(sql)
        else:
            print(f'数据表 {table_name} 已存在')
            print(f'The data table {table_name} already exists.')
        self.cursor.close()

    def write_to_mysql(self, OUTPUT, record, types):
        # 创建一个游标对象
        self.cursor = self.conn.cursor()

        for line in OUTPUT:
            for i in range(len(line)):
                if types[i] == "int" or types[i] == "bigInt":
                    try:
                        line[i] = int(line[i])
                    except Exception as e:
                        print(e)
                        line[i] = 0
                elif types[i] == "double":
                    try:
                        line[i] = float(line[i])
                    except Exception as e:
                        print(e)
                        line[i] = 0.0
                elif types[i] == "datetime":
                    try:
                        line[i] = datetime.datetime.strptime(
                            line[i], '%Y-%m-%d %H:%M:%S')
                    except Exception as e:
                        print(e)
                        line[i] = datetime.datetime.strptime(
                            "1970-01-01 00:00:00", '%Y-%m-%d %H:%M:%S')
                elif types[i] == "date":
                    try:
                        line[i] = datetime.datetime.strptime(
                            line[i], '%Y-%m-%d')
                    except Exception as e:
                        print(e)
                        line[i] = datetime.datetime.strptime(
                            "1970-01-01", '%Y-%m-%d')
                elif types[i] == "time":
                    try:
                        line[i] = datetime.datetime.strptime(
                            line[i], '%H:%M:%S')
                    except Exception as e:
                        print(e)
                        line[i] = datetime.datetime.strptime(
                            "00:00:00", '%H:%M:%S')
            to_write = []
            for i in range(len(line)):
                if record[i]:
                    to_write.append(line[i])
            # 构造插入数据的 SQL 语句, IGNORE表示如果主键重复则忽略
            sql = f'INSERT IGNORE INTO {self.table_name} {self.field_sql} VALUES ('
            for _ in to_write:
                sql += "%s, "
            # 移除最后的逗号并添加闭合的括号
            sql = sql.rstrip(', ') + ")"
            # 执行 SQL 语句
            try:
                self.cursor.execute(sql, to_write)
            except pymysql.OperationalError as e:
                print("Error:", e)
                print("Try to reconnect to the database...")
                self.connect()
                self.cursor = self.conn.cursor() # 重新创建游标对象
                self.cursor.execute(sql, to_write) # 重新执行SQL语句
                # self.write_to_mysql(OUTPUT, record, types)
            except Exception as e:
                print("Error:", e)
                print("Error SQL:", sql, to_write)
                print \
                    ("插入数据库错误，请查看以上的错误提示，然后检查数据的类型是否正确，是否文本过长（超过一万的文本类型要设置为大文本）。")
                print \
                    ("Inserting database error, please check the above error, and then check whether the data type is correct, whether the text is too long (text type over 10,000 should be set to large text).")
                print("重新执行任务时，请删除数据库中的数据表" + self.table_name + "，然后再次运行程序。")
                print("When re-executing the Task, please delete the data table " +
                      self.table_name + " in the database, and then run the program again.")

        # 提交到数据库执行
        self.conn.commit()

        # 关闭游标和连接
        self.cursor.close()

    def remove_duplicate_data(self):
        self.cursor = self.conn.cursor()
        # 删除重复数据
        fields = self.field_sql.replace("(", "").replace(")", "")
        sql = f"CREATE TABLE {self.table_name}_temp AS " + \
              f"SELECT MIN(_id) AS _id, " + fields + \
              f" FROM {self.table_name} GROUP BY " + fields + ";"
        self.cursor.execute(sql)
        sql = f"DELETE FROM {self.table_name};"
        self.cursor.execute(sql)
        sql = f"INSERT INTO {self.table_name} SELECT * FROM {self.table_name}_temp;"
        self.cursor.execute(sql)
        sql = f"DROP TABLE {self.table_name}_temp;"
        self.cursor.execute(sql)
        # 提交到数据库执行
        self.conn.commit()
        # 关闭游标和连接
        self.cursor.close()

    def close(self):
        try:
            self.conn.close()
            print("成功关闭数据库。")
            print("Successfully closed the database.")
        except:
            print("关闭数据库失败。")
            print("Failed to close the database.")

    def __del__(self):
        self.close()
