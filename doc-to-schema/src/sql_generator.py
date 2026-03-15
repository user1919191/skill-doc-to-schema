"""
SQL生成器
生成建表语句和测试数据
"""

from typing import Dict, List
import random


class SQLGenerator:
    def __init__(self, tables: List[Dict], test_data_count: int = 3):
        self.tables = tables
        self.test_data_count = test_data_count

    def generate(self, table: Dict) -> str:
        """生成完整的SQL文件内容"""
        sql = self._generate_create_table(table)
        sql += "\n\n"
        sql += self._generate_test_data(table)
        return sql

    def _generate_create_table(self, table: Dict) -> str:
        """生成建表语句"""
        sql = f"-- {table['comment']}\n"
        sql += f"CREATE TABLE `{table['name']}` (\n"

        # 字段定义
        field_defs = []
        for field in table['fields']:
            field_def = self._generate_field_definition(field)
            field_defs.append(field_def)

        sql += ',\n'.join(field_defs)

        # 索引定义
        if table.get('indexes'):
            sql += ',\n'
            index_defs = []
            for index in table['indexes']:
                index_def = self._generate_index_definition(index)
                index_defs.append(index_def)
            sql += ',\n'.join(index_defs)

        sql += "\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci"
        sql += f" COMMENT='{table['comment']}';"

        return sql

    def _generate_field_definition(self, field: Dict) -> str:
        """生成字段定义"""
        parts = [f"  `{field['name']}`", field['type']]

        # NOT NULL
        if not field.get('nullable', True):
            parts.append('NOT NULL')

        # AUTO_INCREMENT
        if field.get('auto_increment'):
            parts.append('AUTO_INCREMENT')

        # DEFAULT
        if 'default' in field:
            default_value = field['default']
            if default_value in ['CURRENT_TIMESTAMP', 'CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP']:
                parts.append(f'DEFAULT {default_value}')
            else:
                parts.append(f"DEFAULT '{default_value}'")

        # COMMENT
        if 'comment' in field:
            parts.append(f"COMMENT '{field['comment']}'")

        return ' '.join(parts)

    def _generate_index_definition(self, index: Dict) -> str:
        """生成索引定义"""
        fields_str = ', '.join(f"`{f}`" for f in index['fields'])

        if index['type'] == 'PRIMARY KEY':
            return f"  PRIMARY KEY ({fields_str})"
        elif index['type'] == 'UNIQUE KEY':
            return f"  UNIQUE KEY `{index['name']}` ({fields_str})"
        else:
            return f"  KEY `{index['name']}` ({fields_str})"

    def _generate_test_data(self, table: Dict) -> str:
        """生成测试数据"""
        sql = f"-- 测试数据\n"

        # 获取非自增、非默认值的字段
        insert_fields = []
        for field in table['fields']:
            if not field.get('auto_increment') and 'default' not in field:
                if field['name'] not in ['created_at', 'updated_at']:
                    insert_fields.append(field)

        if not insert_fields:
            return sql + "-- 无需插入测试数据（所有字段都有默认值）\n"

        field_names = ', '.join(f"`{f['name']}`" for f in insert_fields)

        for i in range(1, self.test_data_count + 1):
            values = []
            for field in insert_fields:
                value = self._generate_test_value(field, i)
                values.append(value)

            values_str = ', '.join(values)
            sql += f"INSERT INTO `{table['name']}` ({field_names}) VALUES ({values_str});\n"

        return sql

    def _generate_test_value(self, field: Dict, index: int) -> str:
        """生成测试数据值"""
        field_type = field['type'].upper()
        field_name = field['name']

        # 特殊字段
        if field_name == 'deleted':
            return '0'
        if field_name in ['created_by', 'updated_by']:
            return str(index * 100)

        # 根据类型生成
        if 'INT' in field_type:
            if 'TINYINT(1)' in field_type:
                return str(random.choice([0, 1]))
            return str(random.randint(1, 1000))

        elif 'DECIMAL' in field_type:
            return f"{random.uniform(1, 10000):.2f}"

        elif 'DATETIME' in field_type or 'TIMESTAMP' in field_type:
            return "'2024-01-01 00:00:00'"

        elif 'TEXT' in field_type:
            return f"'测试{field['comment']}{index}'"

        else:  # VARCHAR等字符串类型
            if 'name' in field_name or '名称' in field.get('comment', ''):
                return f"'测试名称{index}'"
            elif 'phone' in field_name or '电话' in field.get('comment', ''):
                return f"'1380013800{index}'"
            elif 'email' in field_name or '邮箱' in field.get('comment', ''):
                return f"'test{index}@example.com'"
            else:
                return f"'测试数据{index}'"
