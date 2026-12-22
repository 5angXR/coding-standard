# TypeScript 语言编码规范与工程指引

本文档定义现代 TypeScript(ES2022+)工程规范, 结合 TypeScript 严格模式(`tsconfig.base.json`)与 Biome(`biome.base.json`)提供统一的格式化, 静态检查与工程基线.

---

## 1. 命名与代码风格

| 类别 | 规范格式 | 示例 | 说明 |
| :--- | :--- | :--- | :--- |
| **模块 / 文件名** | `kebab-case` (或组件 `PascalCase`) | `user-service.ts`, `NavBar.tsx` | 同项目内保持统一风格 |
| **类型 / 接口 / 枚举 / JSX 组件** | `PascalCase` | `UserProfile`, `HttpError`, `BtnGroup` | 避免无意义的 `I` 前缀 |
| **函数与方法** | `camelCase` | `calcTotal()`, `parseCfg()` | 动词或动宾结构, 常见词采用标准缩写 |
| **变量与对象属性** | `camelCase` | `currVal`, `prevState`, `btnEvt`, `retryCnt` | 常见词使用标准缩写(如 `curr`, `prev`, `cfg`, `cnt`, `evt`) |
| **模块级常量** | `UPPER_SNAKE_CASE` | `MAX_RETRY_CNT`, `DEFAULT_TIMEOUT_MS` | 不可变常量 |
| **缩进与排版** | 2 空格缩进, 行宽 100 | `indentWidth: 2`, `lineWidth: 100` | 双引号, 强制分号, `all` 尾随逗号, LF 换行 |

---

## 2. 严格类型系统 (Strict Typing)

- **TS-TYP-01 [MUST]**: 严禁使用显式或隐式 `any`(`noExplicitAny` / `noImplicitAny` / `noImplicitAnyLet`). 外部输入或不确定数据必须先声明为 `unknown`, 经类型守卫或 Schema 校验收窄后再使用.
- **TS-TYP-02 [MUST]**: 所有函数, 方法及导出 API 必须显式标注参数类型与返回类型, 避免依赖隐式推导导致接口契约漂移.
- **TS-TYP-03 [MUST]**: 启用 `noUncheckedIndexedAccess` 与 `exactOptionalPropertyTypes`, 数组/字典索引访问必须显式处理 `undefined`, 禁止滥用非空断言 `!`.
- **TS-TYP-04 [SHOULD]**: 复杂互斥状态优先使用可辨识联合类型(Discriminated Union)并配合 `never` 穷尽检查, 避免用多个布尔标志位组合状态.

---

## 3. 函数式优先与无魔法参数 (Functional Style & No Magic)

- **TS-FNC-01 [SHOULD]**: 优先编写纯函数(Pure Functions)与不可变数据结构, 避免过度依赖 OOP 类继承层级.
- **TS-FNC-02 [MUST]**: 禁止使用 `var`, 禁止重新赋值函数参数(`noParameterAssign`). 默认使用 `const`, `readonly`, `ReadonlyArray<T>` 表达不可变语义.
- **TS-FNC-03 [MUST]**: 禁止在函数签名中使用默认参数值(避免隐藏的行为与魔法默认值). 所有参数应显式传入, 或通过显式字段的 `options` 对象传入.

---

## 4. 错误处理与异步安全 (Error Handling & Async Safety)

- **TS-ERR-01 [MUST]**: 严禁静默吞掉错误, 禁止空的 `catch {}` 代码块(`noEmptyBlockStatements`). 所有捕获的错误必须显式处理, 记录上下文或向上抛出.
- **TS-ERR-02 [MUST]**: 只能抛出 `Error` 实例或其子类(`useThrowOnlyError`), 禁止 `throw "string"` 或裸对象. 包装底层错误时必须保留原始错误链(`new DomainError("msg", { cause: err })`).
- **TS-ERR-03 [MUST]**: 所有返回 `Promise` 的调用必须显式 `await`, `return` 或挂载错误处理, 严禁未处理的 Floating Promise.
- **TS-ERR-04 [SHOULD]**: 对于可预期的业务失败分支, 推荐使用 `Result<T, E>` 联合类型返回值显式建模错误路径, 而非依赖异常控制流.

---

## 5. 模块导入与工程边界 (Modules & Boundaries)

- **TS-MOD-01 [MUST]**: 所有 `import` 语句必须统一放置在文件顶部, 禁止出现未使用的导入或变量(`noUnusedImports` / `noUnusedVariables`).
- **TS-MOD-02 [MUST]**: 纯类型导入必须使用 `import type` 或内联 `type` 修饰符(`useImportType` + `verbatimModuleSyntax`); Node.js 内置模块必须使用 `node:` 协议前缀(`useNodejsImportProtocol`).
- **TS-MOD-03 [SHOULD]**: 优先使用具名导出(Named Export), 避免滥用 `export default`, 提升重构安全性与导入一致性.
- **TS-MOD-04 [MUST]**: 严禁手动修改生成文件或第三方 vendor 文件; 严禁将密钥, Token 或凭据提交至版本库.

---

## 6. 自动化工具链配置

- **格式化与静态检查**: 统一使用 Biome(`biome.base.json` + 项目本地 `biome.json`).
  - `biome.json` 通过 `"extends": ["./biome.base.json"]` 继承基线配置, 项目私有规则直接写在 `biome.json` 中.
- **类型检查**: 统一使用 TypeScript 编译器(`tsconfig.base.json` + 项目本地 `tsconfig.json`).
  - `tsconfig.json` 通过 `"extends": "./tsconfig.base.json"` 继承严格类型基线, 并按项目目录结构配置 `include` / `exclude`.
- **命名规约检查**: 启用 `typescript` profile 后, `ast-grep` 会自动生成 `typescript`(`.ts`, `.mts`, `.cts`)与 `tsx`(`.tsx`)两套命名缩写检查规则(排除 `import_statement` 与 `export_clause`).
- **常用命令**:
  - 类型检查: `npx tsc --noEmit`
  - 格式化与 Lint 校验 (CI): `npx @biomejs/biome ci .`
  - 本地一键修复: `npx @biomejs/biome check --write .`
  - 命名缩写扫描: `ast-grep scan`
