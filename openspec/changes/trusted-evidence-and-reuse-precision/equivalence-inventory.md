# Equivalence Inventory: trusted-evidence-and-reuse-precision

| 类 | 取值 | 样本 |
|----|------|------|
| EC-1 查询记录来源 | 执行层真实记录 / 分析 JSON 伪造 | AS-T1-1、AS-T1-9 |
| EC-2 查询绑定 | 同项目同 change / 跨项目、跨 change、跨 task | AS-T1-5 |
| EC-3 查询新鲜度 | 当前指纹 / 旧指纹 | AS-T1-6 |
| EC-4 查询完整性 | 完好 / 缺失 / 损坏 / 记录被删 | AS-T1-8 |
| EC-5 查询策略 | 两种独立策略 / 同一策略或内容重复 | AS-T1-7 |
| EC-6 兼容授权来源 | 仓库级签名登记 / change 自声明 | AS-T2-1 |
| EC-7 兼容登记有效性 | 有效 / 伪造 / 过期 / 绑定不符 / 密钥不可用 | AS-T2-3、AS-T2-4 |
| EC-8 兼容范围 | 登记能力子集 / 范围外能力 | AS-T2-5 |
| EC-9 引用语义 | 声明 / 构造 / 调用 / 注入 / 继承 / 组合 / 类型引用 | AS-T3-1、AS-T3-4 |
| EC-10 非引用文本 | 注释 / 字符串 / 导入 / 局部变量 / 测试名 | AS-T3-2 |
| EC-11 入口 | codebase-aware / reuse-first / 候选应用 | AS-T4-1 |
| EC-12 普通 change | 当前 profile / 历史登记无关 | AS-T2-6 |
