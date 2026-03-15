"""
数据库表结构设计器
"""

from typing import List, Dict, Any


class SchemaDesigner:
    def __init__(self, entities: List[Dict], table_prefix: str = '',
                 primary_key: str = 'id', auto_index: bool = True,
                 naming_style: str = 'underscore'):
        self.entities = entities
        self.table_prefix = table_prefix
        self.primary_key = primary_key
        self.auto_index = auto_index
        self.naming_style = naming_style
        self.tables = []

    def design(self) -> List[Dict[str, Any]]:
        """设计数据库表结构"""
        for entity in self.entities:
            table = self._design_table(entity)
            self.tables.append(table)

        return self.tables

    def _design_table(self, entity: Dict) -> Dict[str, Any]:
        """设计单个表"""
        table_name = self._generate_table_name(entity['name'])

        # 添加必备字段
        fields = self._add_required_fields()

        # 添加业务字段
        for field in entity['fields']:
            fields.append({
                'name': self._format_field_name(field['name']),
                'type': field['type'],
                'nullable': field.get('nullable', True),
                'unique': field.get('unique', False),
                'comment': field['description']
            })

        # 设计索引
        indexes = self._design_indexes(fields) if self.auto_index else []

        return {
            'name': table_name,
            'comment': entity['description'],
            'fields': fields,
            'indexes': indexes,
            'entity': entity
        }

    def _add_required_fields(self) -> List[Dict]:
        """添加必备字段"""
        return [
            {
                'name': self.primary_key,
                'type': 'BIGINT UNSIGNED',
                'nullable': False,
                'auto_increment': True,
                'primary_key': True,
                'comment': '主键ID'
            },
            {
                'name': 'created_at',
                'type': 'DATETIME',
                'nullable': False,
                'default': 'CURRENT_TIMESTAMP',
                'comment': '创建时间'
            },
            {
                'name': 'updated_at',
                'type': 'DATETIME',
                'nullable': False,
                'default': 'CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP',
                'comment': '更新时间'
            },
            {
                'name': 'created_by',
                'type': 'BIGINT UNSIGNED',
                'nullable': False,
                'comment': '创建人ID'
            },
            {
                'name': 'updated_by',
                'type': 'BIGINT UNSIGNED',
                'nullable': False,
                'comment': '更新人ID'
            },
            {
                'name': 'deleted',
                'type': 'TINYINT(1)',
                'nullable': False,
                'default': '0',
                'comment': '是否删除(0:否 1:是)'
            }
        ]

    def _generate_table_name(self, entity_name: str) -> str:
        """生成表名"""
        # 移除特殊字符，转换为下划线命名
        name = entity_name.lower()
        name = name.replace(' ', '_').replace('-', '_')
        # 移除非字母数字下划线的字符
        name = ''.join(c for c in name if c.isalnum() or c == '_')

        if self.table_prefix:
            return f"{self.table_prefix}{name}"
        return name

    def _format_field_name(self, field_name: str) -> str:
        """格式化字段名"""
        if self.naming_style == 'camelCase':
            return self._to_camel_case(field_name)
        else:
            return self._to_underscore(field_name)

    def _to_underscore(self, name: str) -> str:
        """转换为下划线命名"""
        name = name.lower()
        name = name.replace(' ', '_').replace('-', '_')
        return ''.join(c for c in name if c.isalnum() or c == '_')

    def _to_camel_case(self, name: str) -> str:
        """转换为驼峰命名"""
        parts = name.replace('-', '_').split('_')
        return parts[0].lower() + ''.join(p.capitalize() for p in parts[1:])

    def _design_indexes(self, fields: List[Dict]) -> List[Dict]:
        """设计索引"""
        indexes = []

        # 主键索引
        for field in fields:
            if field.get('primary_key'):
                indexes.append({
                    'name': 'PRIMARY',
                    'type': 'PRIMARY KEY',
                    'fields': [field['name']]
                })

        # 唯一索引
        for field in fields:
            if field.get('unique') and not field.get('primary_key'):
                index_name = f"uk_{field['name']}"
                indexes.append({
                    'name': index_name,
                    'type': 'UNIQUE KEY',
                    'fields': [field['name'], 'deleted']
                })

        # 普通索引（为常用查询字段添加）
        index_keywords = ['name', 'code', 'status', 'type']
        for field in fields:
            if any(kw in field['name'] for kw in index_keywords):
                if not field.get('primary_key') and not field.get('unique'):
                    index_name = f"idx_{field['name']}"
                    indexes.append({
                        'name': index_name,
                        'type': 'KEY',
                        'fields': [field['name']]
                    })

        return indexes

    def generate_design_doc(self, table: Dict) -> str:
        """生成设计文档"""
        doc = f"# {table['name']} 表设计文档\n\n"
        doc += f"## 表说明\n\n{table['comment']}\n\n"
        doc += f"## 字段说明\n\n"
        doc += "| 字段名 | 类型 | 是否必填 | 说明 |\n"
        doc += "|--------|------|----------|------|\n"

        for field in table['fields']:
            nullable = '否' if not field.get('nullable', True) else '是'
            doc += f"| {field['name']} | {field['type']} | {nullable} | {field['comment']} |\n"

        if table['indexes']:
            doc += f"\n## 索引设计\n\n"
            for index in table['indexes']:
                fields_str = ', '.join(index['fields'])
                doc += f"- {index['type']} `{index['name']}` ({fields_str})\n"

        doc += f"\n## 设计说明\n\n"
        doc += "- 使用软删除机制（deleted字段）\n"
        doc += "- 包含创建时间、更新时间、创建人、更新人等审计字段\n"
        doc += "- 所有字段都有明确的注释说明\n"

        return doc
