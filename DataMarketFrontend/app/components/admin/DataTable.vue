<script setup lang="ts">
  interface Column {
    key: string
    label: string
    width?: string
  }

  interface Props {
    columns: Column[]
    data: any[]
    loading?: boolean
  }

  defineProps<Props>()

  const emit = defineEmits<{
    edit: [item: any]
    delete: [item: any]
  }>()
</script>

<template>
  <div class="data-table">
    <div v-if="loading" class="loading">加载中...</div>
    <table v-else-if="data && data.length > 0">
      <thead>
        <tr>
          <th v-for="column in columns" :key="column.key" :style="{ width: column.width }">
            {{ column.label }}
          </th>
          <th style="width: 180px">操作</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="item in data" :key="item.id">
          <td v-for="column in columns" :key="column.key">
            <slot :name="`cell-${column.key}`" :item="item">
              {{ item[column.key] }}
            </slot>
          </td>
          <td class="actions">
            <button class="btn-edit" @click="emit('edit', item)">编辑</button>
            <button class="btn-delete" @click="emit('delete', item)">删除</button>
          </td>
        </tr>
      </tbody>
    </table>
    <div v-else class="empty">暂无数据</div>
  </div>
</template>

<style scoped>
  .data-table {
    background: white;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    overflow: hidden;
  }

  .loading,
  .empty {
    padding: 3rem;
    text-align: center;
    color: #7f8c8d;
  }

  table {
    width: 100%;
    border-collapse: collapse;
  }

  thead {
    background-color: #f8f9fa;
  }

  th {
    padding: 1rem;
    text-align: left;
    font-weight: 600;
    color: #2c3e50;
    border-bottom: 2px solid #e0e0e0;
  }

  td {
    padding: 1rem;
    border-bottom: 1px solid #e0e0e0;
    color: #2c3e50;
  }

  tbody tr:hover {
    background-color: #f8f9fa;
  }

  .actions {
    display: flex;
    gap: 0.5rem;
  }

  .btn-edit,
  .btn-delete {
    padding: 0.4rem 0.8rem;
    border: none;
    border-radius: 4px;
    cursor: pointer;
    font-size: 0.875rem;
    transition: all 0.3s;
  }

  .btn-edit {
    background-color: #3498db;
    color: white;
  }

  .btn-edit:hover {
    background-color: #2980b9;
  }

  .btn-delete {
    background-color: #e74c3c;
    color: white;
  }

  .btn-delete:hover {
    background-color: #c0392b;
  }
</style>
