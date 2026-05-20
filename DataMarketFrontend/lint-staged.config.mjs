// 此配置由 DataMarketFrontend/.husky/pre-commit 从 git 根目录调用
// 文件路径由 lint-staged 传入，为相对 git 根目录的路径
export default {
  'DataMarketFrontend/app/**/*.{ts,vue,js}': (filenames) => {
    // eslint 需要相对于 DataMarketFrontend/ 的路径
    const rel = filenames
      .map((f) => f.replace(/.*?DataMarketFrontend[/\\]/, ''))
      .map((f) => `"${f}"`)
      .join(' ')

    return [
      // prettier 接受绝对路径，会自动找到 DataMarketFrontend/.prettierrc
      `DataMarketFrontend/node_modules/.bin/prettier --write ${filenames.map((f) => `"${f}"`).join(' ')}`,
      // eslint 从 DataMarketFrontend/ 目录执行，找到 eslint.config.ts
      `sh -c 'cd DataMarketFrontend && node_modules/.bin/eslint --fix ${rel}'`,
    ]
  },
}
