// 此配置由 .githooks/pre-commit 从 git 根目录调用
// filenames 为相对 git 根目录的绝对路径
export default {
  'DataMarketFrontend/app/**/*.{ts,vue,js}': (filenames) => {
    const rel = filenames
      .map((f) => f.replace(/.*?DataMarketFrontend[/\\]/, ''))
      .map((f) => `"${f}"`)
      .join(' ')

    return [
      // 1. prettier 格式化
      `DataMarketFrontend/node_modules/.bin/prettier --write ${filenames.map((f) => `"${f}"`).join(' ')}`,
      // 2. eslint 修复
      `sh -c 'cd DataMarketFrontend && node_modules/.bin/eslint --fix ${rel}'`,
      // 3. TypeScript 类型检查：输出中含 "error TS" 则中止提交
      `sh -c 'cd DataMarketFrontend && out=$(node_modules/.bin/vue-tsc --noEmit -p .nuxt/tsconfig.app.json 2>&1); echo "$out" | grep -v "^\\[Vue\\]"; echo "$out" | grep -q "error TS" && exit 1 || exit 0'`,
    ]
  },
}
