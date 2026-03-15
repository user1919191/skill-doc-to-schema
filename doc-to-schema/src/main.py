#!/usr/bin/env python3
"""
doc-to-schema 主程序
从需求文档生成数据库设计方案
"""

import argparse
import os
import sys
from pathlib import Path
from doc_parser import DocParser
from schema_designer import SchemaDesigner
from sql_generator import SQLGenerator
from po_generator import POGenerator


def main():
    parser = argparse.ArgumentParser(description='从需求文档生成数据库设计方案')
    parser.add_argument('--doc-path', required=True, help='需求文档路径')
    parser.add_argument('--table-prefix', default='', help='表名前缀')
    parser.add_argument('--primary-key', default='id', help='主键字段名')
    parser.add_argument('--test-data-count', type=int, default=3, help='测试数据条数')
    parser.add_argument('--auto-index', type=bool, default=True, help='是否自动添加索引')
    parser.add_argument('--naming-style', default='underscore', choices=['underscore', 'camelCase'], help='字段命名规则')
    parser.add_argument('--orm-framework', default='mybatis-plus', choices=['mybatis-plus', 'mybatis', 'jdbc'], help='ORM框架')
    parser.add_argument('--output-dir', default='tmp', help='输出目录')

    args = parser.parse_args()

    # 读取文档内容
    try:
        with open(args.doc_path, 'r', encoding='utf-8') as f:
            doc_content = f.read()
    except Exception as e:
        print(f"错误：无法读取文档 {args.doc_path}: {e}")
        sys.exit(1)

    # 解析文档
    print("正在解析需求文档...")
    doc_parser = DocParser(doc_content)
    entities = doc_parser.parse()

    # 设计数据库表结构
    print("正在设计数据库表结构...")
    schema_designer = SchemaDesigner(
        entities=entities,
        table_prefix=args.table_prefix,
        primary_key=args.primary_key,
        auto_index=args.auto_index,
        naming_style=args.naming_style
    )
    tables = schema_designer.design()

    # 创建输出目录
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # 生成SQL文件
    print("正在生成SQL文件...")
    sql_generator = SQLGenerator(
        tables=tables,
        test_data_count=args.test_data_count
    )

    for table in tables:
        sql_content = sql_generator.generate(table)
        sql_file = output_dir / f"{table['name']}.sql"
        with open(sql_file, 'w', encoding='utf-8') as f:
            f.write(sql_content)
        print(f"  生成: {sql_file}")

        # 生成设计文档
        design_content = schema_designer.generate_design_doc(table)
        design_file = output_dir / f"{table['name']}_design.md"
        with open(design_file, 'w', encoding='utf-8') as f:
            f.write(design_content)
        print(f"  生成: {design_file}")

    # 生成PO类
    print("正在生成PO类...")
    po_generator = POGenerator(
        tables=tables,
        orm_framework=args.orm_framework
    )

    for table in tables:
        po_content = po_generator.generate(table)
        class_name = po_generator.get_class_name(table['name'])
        po_file = output_dir / f"{class_name}PO.java"
        with open(po_file, 'w', encoding='utf-8') as f:
            f.write(po_content)
        print(f"  生成: {po_file}")

    print(f"\n完成！所有文件已输出到 {output_dir}")


if __name__ == '__main__':
    main()
