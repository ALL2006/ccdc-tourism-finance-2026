/**
 * Markdown 渲染工具
 * 用于将 Markdown 文本转换为 HTML
 */

// 简单的 Markdown 解析器（不依赖外部库）
export const renderMarkdown = (text: string): string => {
  if (!text) return ''

  let html = text

  // 转义 HTML 特殊字符（但保留我们需要的格式）
  // html = html.replace(/&/g, '&amp;')
  // html = html.replace(/</g, '&lt;')
  // html = html.replace(/>/g, '&gt;')

  // 标题处理 (## ### #### 等)
  html = html.replace(/^#### (.+)$/gm, '<h4 class="md-h4">$1</h4>')
  html = html.replace(/^### (.+)$/gm, '<h3 class="md-h3">$1</h3>')
  html = html.replace(/^## (.+)$/gm, '<h2 class="md-h2">$1</h2>')
  html = html.replace(/^# (.+)$/gm, '<h1 class="md-h1">$1</h1>')

  // 粗体 **text**
  html = html.replace(/\*\*(.+?)\*\*/g, '<strong class="md-strong">$1</strong>')

  // 斜体 *text*
  html = html.replace(/\*(.+?)\*/g, '<em class="md-em">$1</em>')

  // 无序列表
  html = html.replace(/^- (.+)$/gm, '<li class="md-li">$1</li>')
  // 将连续的 li 包装在 ul 中
  html = html.replace(/(<li class="md-li">.*<\/li>\n?)+/g, (match) => {
    return `<ul class="md-ul">${match}</ul>`
  })

  // 有序列表
  html = html.replace(/^\d+\. (.+)$/gm, '<li class="md-li-ol">$1</li>')
  html = html.replace(/(<li class="md-li-ol">.*<\/li>\n?)+/g, (match) => {
    return `<ol class="md-ol">${match}</ol>`
  })

  // 段落处理（连续的非空行包装在 p 标签中）
  const lines = html.split('\n')
  const processedLines: string[] = []
  let inParagraph = false
  let paragraphContent: string[] = []

  for (const line of lines) {
    const trimmedLine = line.trim()

    // 跳过已处理的标签
    if (
      trimmedLine.startsWith('<h') ||
      trimmedLine.startsWith('<ul') ||
      trimmedLine.startsWith('<ol') ||
      trimmedLine.startsWith('<li') ||
      trimmedLine.startsWith('</ul') ||
      trimmedLine.startsWith('</ol') ||
      trimmedLine === ''
    ) {
      // 如果之前有段落内容，先关闭段落
      if (inParagraph && paragraphContent.length > 0) {
        processedLines.push(`<p class="md-p">${paragraphContent.join(' ')}</p>`)
        paragraphContent = []
        inParagraph = false
      }
      processedLines.push(line)
    } else {
      // 普通文本，加入段落
      inParagraph = true
      paragraphContent.push(trimmedLine)
    }
  }

  // 处理最后的段落
  if (paragraphContent.length > 0) {
    processedLines.push(`<p class="md-p">${paragraphContent.join(' ')}</p>`)
  }

  html = processedLines.join('\n')

  // 换行处理
  html = html.replace(/\n\n/g, '\n')
  html = html.replace(/\n/g, '<br>')

  return html
}

/**
 * 获取 Markdown 渲染的样式
 */
export const getMarkdownStyles = (): string => `
.md-h1 {
  font-size: 24px;
  font-weight: 700;
  color: #1a1a1a;
  margin: 20px 0 12px 0;
  padding-bottom: 8px;
  border-bottom: 2px solid #409eff;
}

.md-h2 {
  font-size: 20px;
  font-weight: 600;
  color: #303133;
  margin: 16px 0 10px 0;
  padding-left: 10px;
  border-left: 4px solid #67c23a;
}

.md-h3 {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
  margin: 14px 0 8px 0;
}

.md-h4 {
  font-size: 16px;
  font-weight: 500;
  color: #606266;
  margin: 12px 0 6px 0;
}

.md-p {
  font-size: 14px;
  line-height: 1.8;
  color: #303133;
  margin: 8px 0;
}

.md-strong {
  font-weight: 600;
  color: #1a1a1a;
}

.md-em {
  font-style: italic;
  color: #606266;
}

.md-ul, .md-ol {
  margin: 10px 0;
  padding-left: 24px;
}

.md-li, .md-li-ol {
  font-size: 14px;
  line-height: 1.8;
  color: #303133;
  margin: 4px 0;
}
`
