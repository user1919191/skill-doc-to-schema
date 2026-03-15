"""
PO类生成器
生成Java PO实体类
"""

from typing import Dict, List


class POGenerator:
    def __init__(self, tables: List[Dict], orm_framework: str = 'mybatis-plus'):
        self.tables = tables
        self.orm_framework = orm_framework

    def generate(self, table: Dict) -> str:
        """生成PO类"""
        class_name = self.get_class_name(table['name'])

        java_code = self._generate_imports(table)
        java_code += "\n"
        java_code += self._generate_class_annotation(table)
        java_code += f"public class {class_name}PO {{\n\n"

        # 字段定义
        for field in table['fields']:
            java_code += self._generate_field(field)
            java_code += "\n"

        java_code += "}\n"

        return java_code

    def get_class_name(self, table_name: str) -> str:
        """从表名生成类名"""
        # 移除表前缀
        parts = table_name.split('_')
        # 转换为大驼峰
        class_name = ''.join(p.capitalize() for p in parts)
        return class_name

    def _generate_imports(self, table: Dict) -> str:
        """生成import语句"""
        imports = []

        if self.orm_framework == 'mybatis-plus':
            imports.append("import com.baomidou.mybatisplus.annotation.TableName;")
            imports.append("import com.baomidou.mybatisplus.annotation.TableId;")
            imports.append("import com.baomidou.mybatisplus.annotation.IdType;")
            imports.append("import com.baomidou.mybatisplus.annotation.TableField;")
            imports.append("import com.baomidou.mybatisplus.annotation.TableLogic;")

        imports.append("import lombok.Data;")
        imports.append("import java.time.LocalDateTime;")
        imports.append("import java.math.BigDecimal;")

        return '\n'.join(imports) + '\n'

    def _generate_class_annotation(self, table: Dict) -> str:
        """生成类注解"""
        annotations = []
        annotations.append("@Data")

        if self.orm_framework == 'mybatis-plus':
            annotations.append(f'@TableName("{table["name"]}")')

        return '\n'.join(annotations) + '\n'

    def _generate_field(self, field: Dict) -> str:
        """生成字段定义"""
        java_code = ""

        # 字段注释
        java_code += f"    /**\n"
        java_code += f"     * {field['comment']}\n"
        java_code += f"     */\n"

        # 字段注解
        if self.orm_framework == 'mybatis-plus':
            if field.get('primary_key'):
                java_code += "    @TableId(type = IdType.AUTO)\n"
            elif field['name'] == 'deleted':
                java_code += "    @TableLogic\n"
            else:
                java_code += f'    @TableField("{field["name"]}")\n'

        # 字段定义
        java_type = self._map_to_java_type(field['type'])
        java_field_name = self._to_camel_case(field['name'])
        java_code += f"    private {java_type} {java_field_name};\n"

        return java_code

    def _map_to_java_type(self, sql_type: str) -> str:
        """将SQL类型映射为Java类型"""
        sql_type_upper = sql_type.upper()

        if 'BIGINT' in sql_type_upper:
            return 'Long'
        elif 'INT' in sql_type_upper:
            if 'TINYINT(1)' in sql_type_upper:
                return 'Boolean'
            return 'Integer'
        elif 'DECIMAL' in sql_type_upper:
            return 'BigDecimal'
        elif 'DATETIME' in sql_type_upper or 'TIMESTAMP' in sql_type_upper:
            return 'LocalDateTime'
        elif 'TEXT' in sql_type_upper or 'VARCHAR' in sql_type_upper:
            return 'String'
        else:
            return 'String'

    def _to_camel_case(self, name: str) -> str:
        """转换为驼峰命名"""
        parts = name.split('_')
        return parts[0] + ''.join(p.capitalize() for p in parts[1:])
