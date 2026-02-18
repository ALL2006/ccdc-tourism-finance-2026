<script setup lang="ts">
import { computed } from 'vue'
import { ElTag, ElIcon } from 'element-plus'
import { WarningFilled, InfoFilled, CircleCheckFilled } from '@element-plus/icons-vue'
import type { RiskLevel } from '@/api/types'
import { getRiskLevelColor, getRiskLevelText } from '@/utils/format'

interface Props {
  level: RiskLevel
  size?: 'large' | 'default' | 'small'
  showIcon?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  size: 'default',
  showIcon: true
})

const color = computed(() => getRiskLevelColor(props.level))
const text = computed(() => getRiskLevelText(props.level))

const iconMap = {
  high: WarningFilled,
  medium: InfoFilled,
  low: CircleCheckFilled
}

const icon = computed(() => iconMap[props.level])
</script>

<template>
  <ElTag
    :type="level === 'high' ? 'danger' : level === 'medium' ? 'warning' : 'success'"
    :size="size"
    class="risk-badge"
    :style="{ '--risk-color': color }"
  >
    <ElIcon v-if="showIcon" class="risk-icon">
      <component :is="icon" />
    </ElIcon>
    <span class="risk-text">{{ text }}风险</span>
  </ElTag>
</template>

<style scoped lang="scss">
.risk-badge {
  :deep(.el-icon) {
    margin-right: 4px;
  }

  :deep(.el-tag__content) {
    display: flex;
    align-items: center;
  }
}
</style>
