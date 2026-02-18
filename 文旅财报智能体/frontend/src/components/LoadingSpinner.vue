<script setup lang="ts">
import { computed } from 'vue'
import { ElIcon } from 'element-plus'
import { Loading } from '@element-plus/icons-vue'

interface Props {
  size?: number
  color?: string
  text?: string
}

const props = withDefaults(defineProps<Props>(), {
  size: 40,
  color: '#409eff',
  text: ''
})

const iconStyle = computed(() => ({
  fontSize: `${props.size}px`,
  color: props.color
}))
</script>

<template>
  <div class="loading-spinner">
    <el-icon class="is-loading" :style="iconStyle">
      <Loading />
    </el-icon>
    <p v-if="text" class="loading-text">{{ text }}</p>
  </div>
</template>

<style scoped lang="scss">
.loading-spinner {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: var(--spacing-md);
  padding: var(--spacing-xl);

  .loading-text {
    margin: 0;
    font-size: 14px;
    color: var(--text-secondary);
  }
}
</style>
