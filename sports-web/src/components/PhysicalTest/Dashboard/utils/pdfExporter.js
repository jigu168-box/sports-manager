/**
 * PDF导出工具 - 使用浏览器打印
 * 最简单、最可靠的方案
 */

/**
 * 导出页面为PDF - 使用浏览器打印
 * @param {HTMLElement} element - 要导出的DOM元素
 * @param {Object} options - 配置选项
 */
export const exportToPDF = async (element, options = {}) => {
  const {
    filename = 'report.pdf',
    title = '数据报告',
    statistics = {}
  } = options

  try {
    // 创建打印样式
    const printStyle = document.createElement('style')
    printStyle.id = 'pdf-print-style'
    printStyle.textContent = `
      @media print {
        /* 隐藏不需要打印的元素 */
        body > *:not(.print-content) {
          display: none !important;
        }
        
        /* 打印内容样式 */
        .print-content {
          display: block !important;
          position: absolute;
          top: 0;
          left: 0;
          width: 100%;
          background: white;
          padding: 20px;
        }
        
        /* 页面设置 */
        @page {
          size: A4 landscape;
          margin: 15mm;
        }
        
        /* 确保内容不被截断 */
        .print-content * {
          page-break-inside: avoid;
          break-inside: avoid;
        }
        
        /* 区块之间可以分页 */
        [class*="panel"],
        [class*="chartsSection"],
        [class*="dataTable"] {
          page-break-inside: avoid;
          break-inside: avoid;
          page-break-after: auto;
          break-after: auto;
          margin-bottom: 20px;
        }
        
        /* 隐藏头部工具栏 */
        [class*="header"] {
          display: none !important;
        }
        
        /* 隐藏页脚 */
        [class*="footer"] {
          display: none !important;
        }
        
        /* 确保图表正确显示 */
        canvas {
          max-width: 100% !important;
          height: auto !important;
        }
        
        /* 表格样式 */
        table {
          page-break-inside: auto;
        }
        
        tr {
          page-break-inside: avoid;
          page-break-after: auto;
        }
      }
    `
    document.head.appendChild(printStyle)
    
    // 克隆要打印的内容
    const printContent = element.cloneNode(true)
    printContent.classList.add('print-content')
    
    // 添加标题
    const titleElement = document.createElement('div')
    titleElement.style.cssText = `
      text-align: center;
      margin-bottom: 20px;
      padding-bottom: 10px;
      border-bottom: 2px solid #667eea;
    `
    titleElement.innerHTML = `
      <h1 style="color: #667eea; margin: 0; font-size: 24px;">体测数据驾驶舱</h1>
      <p style="color: #8c8c8c; margin: 10px 0 0 0; font-size: 14px;">
        Physical Test Data Dashboard - ${new Date().toLocaleDateString()}
      </p>
    `
    printContent.insertBefore(titleElement, printContent.firstChild)
    
    // 添加到body
    document.body.appendChild(printContent)
    
    // 等待一下确保内容渲染完成
    await new Promise(resolve => setTimeout(resolve, 500))
    
    // 触发打印
    window.print()
    
    // 清理
    setTimeout(() => {
      document.body.removeChild(printContent)
      document.head.removeChild(printStyle)
    }, 1000)
    
    return true
  } catch (error) {
    console.error('PDF导出失败:', error)
    throw error
  }
}

export default exportToPDF
