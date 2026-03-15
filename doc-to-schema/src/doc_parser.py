"""
文档解析器
从需求文档中提取业务实体和字段信息
"""

import re
from typing import List, Dict, Any


class DocParser:
    def __init__(self, content: str):
        self.content = content
        self.entities = []

    def parse(self) -> List[Dict[str, Any]]:
        """解析文档，提取业务实体"""
        # 按段落分割
        sections = self._split_sections()

        for section in sections:
            entity = self._extract_entity(section)
            if entity:
                self.entities.append(entity)

        return self.entities

    def _split_sections(self) -> List[str]:
        """将文档分割成段落"""
        # 按标题分割（支持 # ## ### 等markdown标题）
        sections = re.split(r'\n#{1,6}\s+', self.content)
        return [s.strip() for s in sections if s.strip()]

    def _extract_entity(self, section: str) -> Dict[str, Any]:
        """从段落中提取实体信息"""
        lines = section.split('\n')
        if not lines:
            return None

        # 第一行作为实体名称
        entity_name = lines[0].strip()
        if not entity_name:
            return None

        # 提取字段信息
        fields = []
        for line in lines[1:]:
            field = self._extract_field(line)
            if field:
                fields.append(field)

        if not fields:
            return None

        return {
            'name': entity_name,
            'description': entity_name,
            'fields': fields,
            'raw_content': section
        }

    def _extract_field(self, line: str) -> Dict[str, Any]:
        """从一行文本中提取字段信息"""
        line = line.strip()
        if not line or line.startswith('#'):
            return None

        # 尝试匹配常见的字段描述模式
        # 例如：字段名：描述
        # 例如：- 字段名：描述
        # 例如：字段名 (类型)：描述

        patterns = [
            r'^[-*]\s*(.+?)[:：]\s*(.+)$',  # - 字段名：描述
            r'^(.+?)[:：]\s*(.+)$',          # 字段名：描述
            r'^[-*]\s*(.+?)\s*\((.+?)\)[:：]?\s*(.*)$',  # - 字段名 (类型)：描述
            r'^(.+?)\s*\((.+?)\)[:：]?\s*(.*)$',         # 字段名 (类型)：描述
        ]

        for pattern in patterns:
            match = re.match(pattern, line)
            if match:
                groups = match.groups()
                if len(groups) == 2:
                    field_name, description = groups
                    field_type = self._infer_type(description)
                elif len(groups) == 3:
                    field_name, field_type, description = groups
                    if not description:
                        description = field_name
                else:
                    continue

                return {
                    'name': field_name.strip(),
                    'type': field_type.strip() if field_type else 'VARCHAR(255)',
                    'description': description.strip(),
                    'nullable': self._is_nullable(description),
                    'unique': self._is_unique(description)
                }

        return None

    def _infer_type(self, description: str) -> str:
        """根据描述推断字段类型"""
        desc_lower = description.lower()

        # 数字类型
        if any(kw in desc_lower for kw in ['数量', '金额', '价格', '总计', '小计']):
            if any(kw in desc_lower for kw in ['金额', '价格']):
                return 'DECIMAL(19,2)'
            return 'INT'

        # 日期时间
        if any(kw in desc_lower for kw in ['时间', '日期', 'time', 'date']):
            return 'DATETIME'

        # 布尔类型
        if any(kw in desc_lower for kw in ['是否', '启用', '禁用', '状态']):
            return 'TINYINT(1)'

        # 长文本
        if any(kw in desc_lower for kw in ['描述', '备注', '说明', '内容', '详情']):
            return 'TEXT'

        # 默认字符串
        return 'VARCHAR(255)'

    def _is_nullable(self, description: str) -> bool:
        """判断字段是否可为空"""
        desc_lower = description.lower()
        if any(kw in desc_lower for kw in ['必填', '必须', 'required', '不能为空']):
            return False
        if any(kw in desc_lower for kw in ['可选', 'optional', '可为空']):
            return True
        return True  # 默认可为空

    def _is_unique(self, description: str) -> bool:
        """判断字段是否唯一"""
        desc_lower = description.lower()
        return any(kw in desc_lower for kw in ['唯一', 'unique', '不重复'])
