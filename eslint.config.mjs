// 《工程执行守则》JavaScript 硬强制层 — 复制到项目根目录即生效（eslint 10 扁平配置）
export default [
  {
    files: ["**/*.js", "**/*.mjs", "**/*.cjs"],
    ignores: ["node_modules/**", "dist/**", "build/**", "coverage/**"],
    languageOptions: {
      ecmaVersion: 2024,
      sourceType: "module",
      globals: {
        // node
        console: "readonly", process: "readonly", module: "readonly",
        require: "readonly", __dirname: "readonly", __filename: "readonly",
        Buffer: "readonly", global: "readonly", setTimeout: "readonly",
        setInterval: "readonly", clearTimeout: "readonly", clearInterval: "readonly",
        URL: "readonly", URLSearchParams: "readonly",
        // browser（通用项目两者都给）
        window: "readonly", document: "readonly", fetch: "readonly",
        localStorage: "readonly", navigator: "readonly",
      },
    },
    rules: {
      // 守则 13：错误不传播，失败要暴露
      "no-empty": "error",            // 禁止空 {} / catch {} 静默吞错
      "no-throw-literal": "error",    // 只允许 throw Error，字符串异常无法追踪
      // 守则 3/12：禁止任意代码执行
      "no-eval": "error",
      "no-implied-eval": "error",
      "no-new-func": "error",
      // 守则 15/22：最小改动、交付自查（死代码）
      "no-unused-vars": "error",
      "no-undef": "error",
      // 正确性
      "eqeqeq": "error",
      "no-var": "error",
      "prefer-const": "error",
    },
  },

  // ── 守则 9/15：目录边界（依赖图互斥）— 可启用的模板段 ──────────────
  // 用法：本 kit 没有真实 src 结构，示例 patterns 全部注释掉，默认零匹配、
  // 不影响 verify.sh。接入自己的项目时：把下面注释里的示例按项目路径改好，
  // 取消注释（或替换成自己的目录占位）即可生效。
  // 启用示例时需为该目录单独加 `files` 作用域分块（如 { files: ["renderer/**"], rules: {...} }），
  // 否则为全项目生效。
  // 典型约束：main 与 renderer 等目录不得互相 import（enforcement 第 2 层）。
  {
    // files/ignores 沿用上方配置块，勿重复声明
    rules: {
      "no-restricted-imports": ["error", {
        paths: [],
        patterns: [
          // 示例 1：renderer 目录禁止 import main 目录的模块（按项目改路径）
          // { group: ["main/**", "../main/**"], message: "边界违规：renderer 不得 import main（守则 9/15）" },
          // 示例 2：main 目录禁止 import renderer 目录的模块（按项目改路径）
          // { group: ["renderer/**", "../renderer/**"], message: "边界违规：main 不得 import renderer（守则 9/15）" },
        ],
      }],
    },
  },
];
