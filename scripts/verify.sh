#!/usr/bin/env bash
# 工程执行硬验收 —《工程执行守则》第 20 条的唯一 PASS 来源。
# 用法: ./scripts/verify.sh    任何 FAIL → 退出码 1；全部通过才打印 VERIFY PASS。
# 只有本脚本的真实输出才能作为"已验证"的证据（守则第 1 条）。
set -euo pipefail
cd "$(dirname "$0")/.."

FAILURES=0
note() { printf '\n==> %s\n' "$1"; }
pass() { printf 'PASS  %s\n' "$1"; }
fail() { printf 'FAIL  %s\n' "$1"; FAILURES=$((FAILURES + 1)); }
skip() { printf 'SKIP  %s（原因: %s）\n' "$1" "$2"; }
have() { command -v "$1" >/dev/null 2>&1; }

run_check() { # run_check <名称> <命令...>
  local name="$1"; shift
  note "$name"
  if "$@"; then pass "$name"; else fail "$name"; fi
}

# 有源码文件才跑对应检查；SKIP 也必须可见（守则第 21 条：无法验证要说明）
has_files() { # has_files <find -name 模式...>
  [ -n "$(find . \( "$@" \) \
      -not -path './.git/*' -not -path './node_modules/*' \
      -not -path './.venv/*' -not -path './dist/*' -not -path './build/*' \
      -print -quit)" ]
}

# ── 1. 敏感信息（守则 2/10，python/js/sh 通用）─────────────────────
run_check "secrets 敏感信息扫描" python3 scripts/check-secrets.py .

# ── 2. Python（守则 13/1：裸 except、吞错、硬编码密码、noqa 掩盖）──
if has_files -name '*.py'; then
  ruff_check() { if have ruff; then ruff check .; else uvx --from ruff ruff check .; fi; }
  run_check "python lint (ruff)" ruff_check
else
  skip "python lint (ruff)" "未发现 .py 文件"
fi

# ── 3. JavaScript（守则 13：空 catch 吞错；3/12：eval）──────────────
if has_files -name '*.js' -o -name '*.mjs' -o -name '*.cjs'; then
  eslint_check() { npx --yes eslint .; }
  run_check "javascript lint (eslint)" eslint_check
else
  skip "javascript lint (eslint)" "未发现 .js/.mjs/.cjs 文件"
fi

# ── 4. Shell（守则 13：失败要暴露）──────────────────────────────────
if has_files -name '*.sh'; then
  mapfile -t SH_FILES < <(find . -name '*.sh' \
      -not -path './.git/*' -not -path './node_modules/*' -not -path './.venv/*')
  shellcheck_bin() { if have shellcheck; then shellcheck "$@"; else uvx --from shellcheck-py shellcheck "$@"; fi; }

  run_check "shell lint (shellcheck)" shellcheck_bin "${SH_FILES[@]}"

  note "shell 强制 set -euo pipefail（守则 13）"
  sh_strict_fail=0
  for f in "${SH_FILES[@]}"; do
    if ! grep -qE 'set -euo pipefail|set -eu ' "$f"; then
      echo "  $f: 缺少 set -euo pipefail"; sh_strict_fail=1
    fi
  done
  if [ "$sh_strict_fail" -eq 0 ]; then pass "shell strict mode"; else fail "shell strict mode"; fi

  note "shell 禁止 || true 静默吞错（守则 13，豁免: 行尾 # swallow-ok）"
  if grep -rnE '\|\|[[:space:]]*true' "${SH_FILES[@]}" | grep -v 'swallow-ok'; then
    fail "shell 禁止吞错"
  else
    pass "shell 禁止吞错"
  fi

  note "shell 禁止 eval（守则 3/12：任意代码执行）"
  if grep -rnE '(^|[[:space:]])eval[[:space:]]' "${SH_FILES[@]}" | grep -vE ':[0-9]+:[[:space:]]*#'; then
    fail "shell 禁止 eval"
  else
    pass "shell 禁止 eval"
  fi
else
  skip "shell 检查" "未发现 .sh 文件"
fi

# ── 5. 测试（守则 20：跑与改动直接相关的验证）──────────────────────
if have pytest && { [ -d tests ] || [ -d test ] || [ -n "$(find . -maxdepth 2 -name 'test_*.py' -not -path './.git/*' -print -quit)" ]; }; then
  run_check "pytest" pytest -q
else
  skip "pytest" "未安装 pytest 或未发现测试文件"
fi
if [ -f package.json ] && grep -q '"test"' package.json; then
  run_check "npm test" npm test --if-present
else
  skip "npm test" "package.json 无 test 脚本"
fi

# ── 结论 ────────────────────────────────────────────────────────────
printf '\n'
if [ "$FAILURES" -eq 0 ]; then
  echo "VERIFY PASS"
else
  echo "VERIFY FAIL（$FAILURES 项失败）— 红灯 = 任务未完成，禁止声称完成"
  exit 1
fi
