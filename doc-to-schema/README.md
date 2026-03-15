# doc-to-schema Plugin

上传本地 MD 需求文档，自动解析并生成完整的数据库设计方案，包括 SQL 建表语句、Java PO 类、测试数据和设计文档。

## 核心优势

### 1. 统一文件输出
所有生成的文件统一输出到 `tmp/` 目录，便于管理和使用：
- **SQL 文件**：包含建表语句和测试数据（在同一个文件中）
- **Markdown 文档**：包含表结构、字段说明、测试数据
- **Java PO 类**：根据 ORM 框架生成对应的实体类

**为什么这样设计？**
- 一个 SQL 文件包含完整的表定义和测试数据，可以直接执行
- Markdown 文档便于评审和归档
- 所有文件在同一目录，便于版本管理

### 2. 简化测试数据生成
生成简单的测试数据，不查询真实数据，节省 Token：
- 使用"测试公司A"、"测试用户1"等简单值
- 字段类型匹配，确保可以直接插入数据库
- 覆盖不同租户、不同状态

**为什么不生成真实数据？**
- 节省大量 Token（不需要查询真实公司名、真实邮箱等）
- 测试数据明显是测试数据，避免与生产数据混淆
- 生成速度更快

### 3. 交互式配置体验
使用 AskUserQuestion 工具提供友好的选择框：
- 分两批询问，避免信息过载
- 每个选项都有详细说明和推荐值
- 支持自定义输入（如表名前缀）

**为什么使用交互式配置？**
- 用户无需记忆复杂参数
- 提供推荐配置，降低决策成本
- 更好的用户体验

### 4. 多 ORM 框架支持
- **MyBatis-Plus**（推荐）：生成完整 @TableField 注解，所有字段都有列名映射
- **MyBatis**：生成简单 POJO，依赖 XML resultMap
- **JDBC**：生成纯 POJO，无任何注解

**为什么支持多种 ORM？**
- 不同项目使用不同的 ORM 框架
- MyBatis-Plus 注解更完整，可以直接使用
- 灵活适配不同技术栈

### 5. 智能触发条件
必须同时满足两个条件才触发：
1. 用户上传 MD 文件或提供本地 MD 文件路径
2. 明确提到数据库设计关键词

**为什么这样设计？**
- 避免过于敏感的触发（用户只是想查看文档，不是生成数据库设计）
- 确保用户意图明确
- 减少误触发

## 快速开始

### 基本使用

```
用户：根据这个需求文档生成数据库设计
文档路径：/path/to/设计方案.md
表名前缀用 xxx_

Claude：好的，我会读取文档内容，然后生成数据库设计。

[读取本地 MD 文件内容]
[显示交互式配置选择框]

第一批问题：
1. 表名前缀是什么？（xxx_ / 不需要 / 其他）
2. 主键字段名是什么？（id / 其他）
3. 是否需要创建人/修改人的姓名字段？（是 / 否）

第二批问题：
4. 生成多少条测试数据？（3 / 5 / 10 条）
5. 是否自动添加索引？（是 / 否）
6. 字段命名规则？（下划线 / 驼峰）
7. ORM 框架？（MyBatis-Plus / MyBatis / JDBC）

[用户选择配置后]
[生成数据库设计并输出到 tmp/ 目录]

✅ 完成！生成的文件：
- tmp/xxx_headhunter_company.sql
- tmp/xxx_headhunter_company_design.md
- tmp/HeadhunterCompanyPO.java
```

### 输出示例

#### 1. SQL 文件（`tmp/xxx_headhunter_company.sql`）

```sql
-- ============================================
-- 表名: x
-- xxx_headhunter_company
-- 创建时间: 2026-03-03 20:30:00
-- ============================================

CREATE TABLE `xxx_headhunter_company` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `org_id` BIGINT UNSIGNED NOT NULL COMMENT '租户ID',
  `company_name` VARCHAR(100) NOT NULL DEFAULT '' COMMENT '猎头公司名称',
  `contact_person` VARCHAR(50) NOT NULL DEFAULT '' COMMENT '联系人',
  `contact_phone` CHAR(11) NOT NULL DEFAULT '' COMMENT '联系电话',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `created_by` BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '创建人ID',
  `updated_by` BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '更新人ID',
  `deleted` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除: 0-未删除 1-已删除',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_org_company_name` (`org_id`, `company_name`, `deleted`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='猎头公司表';

-- ============================================
-- 测试数据
-- ============================================

INSERT INTO `xxx_headhunter_company` (`org_id`, `company_name`, `contact_person`, `contact_phone`, `created_by`, `updated_by`)
VALUES (1001, '测试猎头公司A', '张三', '13800138001', 100, 100);

INSERT INTO `xxx_headhunter_company` (`org_id`, `company_name`, `contact_person`, `contact_phone`, `created_by`, `updated_by`)
VALUES (1001, '测试猎头公司B', '李四', '13800138002', 100, 100);

INSERT INTO `xxx_headhunter_company` (`org_id`, `company_name`, `contact_person`, `contact_phone`, `created_by`, `updated_by`)
VALUES (1002, '测试猎头公司C', '王五', '13800138003', 200, 200);
```

**优势：**
- ✅ 建表语句和测试数据在同一个文件中
- ✅ 可以直接执行，无需切换文件
- ✅ 测试数据简单明了，不浪费 Token

#### 2. Markdown 文档（`tmp/xxx_headhunter_company_design.md`）

```markdown
# 数据库表设计文档

## 表名: xxx_headhunter_company

### 表结构

\`\`\`sql
CREATE TABLE `xxx_headhunter_company` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `org_id` BIGINT UNSIGNED NOT NULL COMMENT '租户ID',
  `company_name` VARCHAR(100) NOT NULL DEFAULT '' COMMENT '猎头公司名称',
  ...
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='猎头公司表';
\`\`\`

### 字段说明

| 字段名 | 类型 | 设计原因 |
|--------|------|----------|
| id | BIGINT UNSIGNED | 主键,使用 BIGINT 支持大数据量 |
| org_id | BIGINT UNSIGNED | 租户隔离字段,多租户系统必备 |
| company_name | VARCHAR(100) | 公司名称,VARCHAR 可变长度节省空间 |

### 测试数据

\`\`\`sql
-- 测试数据1 - 租户1001
INSERT INTO `xxx_headhunter_company` (...) VALUES (...);

-- 测试数据2 - 租户1001
INSERT INTO `xxx_headhunter_company` (...) VALUES (...);

-- 测试数据3 - 租户1002
INSERT INTO `xxx_headhunter_company` (...) VALUES (...);
\`\`\`
```

**优势：**
- ✅ 包含 SQL 代码块，便于复制
- ✅ 字段说明表格，便于评审
- ✅ 测试数据示例，便于理解

#### 3. Java PO 类（`tmp/HeadhunterCompanyPO.java`）

```java
package com.moka.ats.jc.core.headhunter.entity;

import com.baomidou.mybatisplus.annotation.*;
import lombok.Data;
import java.time.LocalDateTime;

@Data
@TableName("xxx_headhunter_company")
public class HeadhunterCompanyPO {
    @TableId(type = IdType.AUTO)
    private Long id;

    @TableField("org_id")
    private Long orgId;

    @TableField("company_name")
    private String companyName;

    @TableField("contact_person")
    private String contactPerson;

    @TableField("contact_phone")
    private String contactPhone;

    @TableField(value = "created_at", fill = FieldFill.INSERT)
    private LocalDateTime createdAt;

    @TableField(value = "updated_at", fill = FieldFill.INSERT_UPDATE)
    private LocalDateTime updatedAt;

    @TableField("created_by")
    private Long createdBy;

    @TableField("updated_by")
    private Long updatedBy;

    @TableLogic
    @TableField("deleted")
    private Integer deleted;
}
```

**优势：**
- ✅ 所有字段都有 @TableField 注解
- ✅ 字段名和数据库列名完全对应
- ✅ 可以直接使用，无需手动添加注解

## 设计规范

### 必备字段

所有表必须包含以下字段：

```sql
`id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键ID',
`org_id` BIGINT UNSIGNED NOT NULL COMMENT '租户ID',
`created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
`updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
`created_by` BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '创建人ID',
`updated_by` BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '更新人ID',
`deleted` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '逻辑删除: 0-未删除 1-已删除',
PRIMARY KEY (`id`)
```

**为什么需要这些字段？**
- `id`：主键，使用 BIGINT UNSIGNED 支持大数据量
- `org_id`：租户隔离，多租户系统必备
- `created_at/updated_at`：审计字段，记录数据变更时间
- `created_by/updated_by`：审计字段，记录操作人
- `deleted`：软删除，避免物理删除导致数据丢失

### 字段类型规范

| 数据类型 | SQL 类型 | 默认值 | 说明 |
|---------|---------|--------|------|
| 字符串 | VARCHAR(长度) | '' | 可变长度字符串 |
| 固定长度字符串 | CHAR(长度) | '' | 固定长度，如手机号 |
| 整数 | INT/BIGINT | 0 | 根据数值范围选择 |
| 无符号整数 | INT/BIGINT UNSIGNED | 0 | 用于 ID、数量等 |
| 金额 | DECIMAL(19,2) | 0.00 | 精确存储金额 |
| 时间 | DATETIME | CURRENT_TIMESTAMP | 日期时间 |
| 日期 | DATE | '1970-01-01' | 仅日期 |
| 枚举/状态 | TINYINT | 1 | 注释中说明枚举值 |
| 布尔值 | TINYINT(1) | 0 | 0-否 1-是 |

### 索引规范

- **主键索引**：`PRIMARY KEY (id)`
- **唯一索引**：`UNIQUE KEY uk_org_字段组合 (org_id, field1, field2, deleted)`
- **普通索引**：`KEY idx_org_字段组合 (org_id, field1, field2)`
- **时间索引**：`KEY idx_created_at (created_at)`

**为什么索引要包含 org_id？**
- 多租户系统中，所有查询都需要带 org_id 条件
- 索引包含 org_id 可以提高查询性能
- 唯一索引包含 org_id 和 deleted，确保租户内唯一

### 表属性

```sql
ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci COMMENT='表注释'
```

**为什么使用 utf8mb4？**
- 支持 emoji 和特殊字符
- 兼容性更好

## 测试数据特点

生成的测试数据特点：
- ✅ 简单的测试值（"测试公司A"、"测试用户1"）
- ✅ 字段类型匹配（字符串、整数、日期格式正确）
- ✅ 覆盖不同租户（org_id: 1001, 1002）
- ✅ 覆盖不同状态（如果有状态字段）
- ✅ 数量适中（默认 3-5 条）
- ✅ 直接可用（可以直接插入数据库）

**为什么不生成真实数据？**
- 节省 Token（不需要查询真实公司名、真实邮箱等）
- 测试数据明显是测试数据，避免与生产数据混淆
- 生成速度更快

## 常见问题

### Q: 如何提供需求文档？

A: 支持两种方式：
1. 提供本地 MD 文件的绝对路径（如 `/path/to/design.md`）
2. 直接将 MD 文件内容粘贴到对话中

### Q: 如何指定表名前缀？

A: 在消息中直接提供（如"表名前缀用 xxx_"），或在交互式选择框中填写。

**注意：** 如果用户未在消息中提供表名前缀，Claude 会通过 AskUserQuestion 提供文本框让用户填写。

### Q: 是否支持多表设计？

A: 是的，如果文档中包含多个业务实体，会生成多个表的设计。

### Q: 测试数据会真的插入数据库吗？

A: 不会，测试数据只是 INSERT 语句，不会自动执行。你可以手动执行这些语句。

### Q: 如何自定义字段？

A: 在收集需求阶段告知特殊要求，会根据要求调整字段设计。

### Q: 主键字段名可以自定义吗？

A: 可以，在交互式选择框中选择"其他"，然后在 Other 中填写自定义主键名。

### Q: 为什么所有字段都有 @TableField 注解？

A: 这是为了确保字段名和数据库列名完全对应，避免因命名不一致导致的问题，可以直接使用无需手动添加。

### Q: 可以不生成测试数据吗？

A: 可以，在交互式选择框中选择"0 条"即可。

### Q: 支持哪些 ORM 框架？

A: 支持 MyBatis-Plus（推荐）、MyBatis、JDBC。

### Q: 生成的文件在哪里？

A: 所有文件统一输出到 `tmp/` 目录。

## 项目结构

```
doc-to-schema/
├── .claude-plugin/
│   └── plugin.json              # Plugin 配置
└── skills/doc-to-schema/
    ├── README.md                # 本文件
    ├── SKILL.md                 # Skill 文档（给大模型看）
    ├── requirements.txt         # Python 依赖
    └── src/                     # 核心代码
        ├── main.py              # 主入口
        ├── models.py            # 数据模型
        ├── doc_parser.py        # 文档解析器
        ├── schema_designer.py   # 表结构设计器
        ├── sql_generator.py     # SQL 生成器
        ├── po_generator.py      # PO 生成器
        ├── test_data_generator.py  # 测试数据生成器
        └── utils.py             # 工具函数
```

## 版本历史

### v1.2.0 (2026-03-13)

**移除 Wiki 依赖，改为本地 MD 文件**
- 删除所有 wiki skill 相关逻辑和依赖
- 触发条件改为：用户上传 MD 文件或提供本地 MD 文件路径
- 不再需要 Wiki URL，完全基于本地文件工作
- 更新快速开始示例为本地文件使用方式

### v1.1.0 (2026-03-03)

**优化触发条件**
- 修改前：只要提到"生成建表语句"等关键词就触发，过于敏感
- 修改后：必须同时满足 (1) 用户提供本地文档路径且 (2) 明确提到数据库设计关键词
- 优势：避免误触发，确保用户意图明确

**简化测试数据生成**
- 修改前：生成复杂的真实业务数据，需要查询真实数据，浪费 Token
- 修改后：生成简单的测试数据（"测试公司A"、"测试用户1"），不查询真实数据
- 优势：节省 Token、字段类型匹配、明显是测试数据避免混淆

**统一文件输出到 tmp/ 目录**
- 输出文件：
  - `{table_name}.sql` - SQL 文件（包含建表语句 + 测试数据）
  - `{table_name}_design.md` - Markdown 设计文档
  - `{ClassName}PO.java` - Java PO 类

### v1.0.0 (2024-03-03)
- 初始版本发布
- 基础 SQL 生成功能
- 基础 PO 类生成功能
- 基础测试数据生成功能

## License

MIT
