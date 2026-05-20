# 国际化 (i18n) 使用指南

## 概述

项目通过 `@nuxtjs/i18n` 模块支持中英文切换，配置位于 [`nuxt.config.ts`](../nuxt.config.ts)，语言文件位于 [`i18n/locales/`](../i18n/locales/)。

## 已配置的语言

- 简体中文 (zh-CN) - 默认语言
- English (en-US)

## 使用方法

### 1. 在组件中使用翻译

```vue
<script setup lang="ts">
  const { t } = useI18n()
</script>

<template>
  <div>
    <h1>{{ t('common.home') }}</h1>
    <button>{{ t('common.save') }}</button>
  </div>
</template>
```

### 2. 带参数的翻译

```vue
<script setup lang="ts">
  const { t } = useI18n()
  const taskName = '抓取水杯'
</script>

<template>
  <p>{{ t('dataMarket.confirmDelete', { name: taskName }) }}</p>
</template>
```

语言文件配置：

```typescript
// i18n/locales/zh-CN.ts
export default {
  dataMarket: {
    confirmDelete: '确定删除任务 "{name}"？',
  },
}

// i18n/locales/en-US.ts
export default {
  dataMarket: {
    confirmDelete: 'Are you sure to delete "{name}"?',
  },
}
```

### 3. 在 JavaScript 中使用

```typescript
const { t } = useI18n()

// 显示提示
alert(t('common.success'))

// 确认对话框
if (confirm(t('common.confirm'))) {
  // 执行删除
}
```

### 4. 语言切换组件

项目已提供 `<LanguageSwitcher />` 组件，可直接在任何页面使用：

```vue
<template>
  <div>
    <LanguageSwitcher />
  </div>
</template>
```

### 5. 获取当前语言

```vue
<script setup lang="ts">
  const { locale } = useI18n()

  console.log(locale.value) // 'zh' 或 'en'
</script>
```

### 6. 切换语言

```vue
<script setup lang="ts">
  const { setLocale } = useI18n()

  const switchToEnglish = () => {
    setLocale('en')
  }
</script>
```

## 语言文件结构

语言文件位于 `i18n/locales/` 目录：

```
i18n/locales/
├── zh-CN.ts  # 中文翻译
└── en-US.ts  # 英文翻译
```

### 命名规范

- 使用小驼峰命名
- 按模块分组（common, auth, admin, announcement, product 等）
- 保持中英文键名一致

### 添加新翻译

1. 在 `i18n/locales/zh-CN.ts` 中添加中文翻译
2. 在 `i18n/locales/en-US.ts` 中添加对应的英文翻译
3. 确保两个文件的键名完全一致

示例：

```typescript
// i18n/locales/zh-CN.ts
export default {
  myFeature: {
    title: '我的功能',
    description: '这是一个新功能',
  },
}

// i18n/locales/en-US.ts
export default {
  myFeature: {
    title: 'My Feature',
    description: 'This is a new feature',
  },
}
```

## 注意事项

1. 所有用户可见的文本都应该使用 `t()` 函数包裹
2. 确保中英文翻译同步更新
3. 使用有意义的键名，便于维护
4. 对于动态内容，使用参数传递
5. 日期格式会根据语言自动调整（使用 `toLocaleDateString()`）

## 测试

切换语言后检查：

- 所有文本是否正确翻译
- 表单验证消息是否正确
- 提示和错误消息是否正确
- 日期格式是否符合语言习惯
