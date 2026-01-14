// 体育教学辅助系统 - 主题配置
export const theme = {
  // 主色调 - 体育运动风格
  colors: {
    primary: '#1890ff',      // 主蓝色 - 专业、可信赖
    secondary: '#52c41a',    // 绿色 - 健康、活力
    accent: '#faad14',       // 橙色 - 运动、激情
    warning: '#fa8c16',      // 警告色
    error: '#f5222d',        // 错误色
    success: '#52c41a',      // 成功色
    info: '#1890ff',         // 信息色
    
    // 中性色
    text: {
      primary: '#262626',    // 主要文字
      secondary: '#595959',  // 次要文字
      disabled: '#bfbfbf',   // 禁用文字
      inverse: '#ffffff',    // 反色文字
    },
    
    // 背景色
    background: {
      primary: '#ffffff',    // 主背景
      secondary: '#fafafa',  // 次背景
      tertiary: '#f5f5f5',   // 三级背景
      card: '#ffffff',       // 卡片背景
      hover: '#f0f9ff',      // 悬停背景
    },
    
    // 边框色
    border: {
      light: '#f0f0f0',      // 浅边框
      default: '#d9d9d9',    // 默认边框
      dark: '#bfbfbf',       // 深边框
    },
    
    // 功能色彩
    functional: {
      student: '#1890ff',    // 学生相关
      teacher: '#52c41a',    // 教师相关
      class: '#722ed1',      // 班级相关
      sports: '#faad14',     // 运动相关
      health: '#f5222d',     // 健康相关
    }
  },
  
  // 间距系统
  spacing: {
    xs: 4,
    sm: 8,
    md: 16,
    lg: 24,
    xl: 32,
    xxl: 48,
  },
  
  // 圆角
  borderRadius: {
    sm: 4,
    md: 6,
    lg: 8,
    xl: 12,
  },
  
  // 阴影
  shadows: {
    sm: '0 1px 2px 0 rgba(0, 0, 0, 0.05)',
    md: '0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)',
    lg: '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)',
    xl: '0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04)',
  },
  
  // 字体
  typography: {
    fontFamily: {
      primary: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif',
      mono: 'SFMono-Regular, Consolas, "Liberation Mono", Menlo, Courier, monospace',
    },
    fontSize: {
      xs: 12,
      sm: 14,
      md: 16,
      lg: 18,
      xl: 20,
      xxl: 24,
      xxxl: 32,
    },
    fontWeight: {
      light: 300,
      normal: 400,
      medium: 500,
      semibold: 600,
      bold: 700,
    },
    lineHeight: {
      tight: 1.2,
      normal: 1.5,
      relaxed: 1.75,
    }
  },
  
  // 断点
  breakpoints: {
    xs: 480,
    sm: 576,
    md: 768,
    lg: 992,
    xl: 1200,
    xxl: 1600,
  },
  
  // 动画
  animation: {
    duration: {
      fast: '0.15s',
      normal: '0.3s',
      slow: '0.5s',
    },
    easing: {
      ease: 'cubic-bezier(0.4, 0, 0.2, 1)',
      easeIn: 'cubic-bezier(0.4, 0, 1, 1)',
      easeOut: 'cubic-bezier(0, 0, 0.2, 1)',
      easeInOut: 'cubic-bezier(0.4, 0, 0.2, 1)',
    }
  }
}

// Ant Design 主题配置
export const antdTheme = {
  token: {
    // 主色
    colorPrimary: theme.colors.primary,
    colorSuccess: theme.colors.success,
    colorWarning: theme.colors.warning,
    colorError: theme.colors.error,
    colorInfo: theme.colors.info,
    
    // 字体
    fontFamily: theme.typography.fontFamily.primary,
    fontSize: theme.typography.fontSize.md,
    
    // 圆角
    borderRadius: theme.borderRadius.md,
    borderRadiusLG: theme.borderRadius.lg,
    borderRadiusSM: theme.borderRadius.sm,
    
    // 间距
    padding: theme.spacing.md,
    paddingLG: theme.spacing.lg,
    paddingSM: theme.spacing.sm,
    margin: theme.spacing.md,
    marginLG: theme.spacing.lg,
    marginSM: theme.spacing.sm,
    
    // 阴影
    boxShadow: theme.shadows.md,
    boxShadowSecondary: theme.shadows.sm,
    
    // 背景色
    colorBgContainer: theme.colors.background.card,
    colorBgElevated: theme.colors.background.primary,
    colorBgLayout: theme.colors.background.secondary,
    
    // 文字色
    colorText: theme.colors.text.primary,
    colorTextSecondary: theme.colors.text.secondary,
    colorTextDisabled: theme.colors.text.disabled,
    
    // 边框色
    colorBorder: theme.colors.border.default,
    colorBorderSecondary: theme.colors.border.light,
  },
  
  components: {
    // 布局组件
    Layout: {
      headerBg: theme.colors.background.primary,
      siderBg: '#001529', // 深蓝色侧边栏
      bodyBg: theme.colors.background.secondary,
    },
    
    // 菜单组件
    Menu: {
      itemBg: 'transparent',
      itemSelectedBg: theme.colors.primary,
      itemHoverBg: 'rgba(255, 255, 255, 0.1)',
      itemSelectedColor: theme.colors.text.inverse,
    },
    
    // 卡片组件
    Card: {
      headerBg: theme.colors.background.primary,
      bodyPadding: theme.spacing.lg,
      borderRadiusLG: theme.borderRadius.lg,
      boxShadow: theme.shadows.sm,
    },
    
    // 按钮组件
    Button: {
      borderRadius: theme.borderRadius.md,
      fontWeight: theme.typography.fontWeight.medium,
    },
    
    // 表格组件
    Table: {
      headerBg: theme.colors.background.tertiary,
      headerColor: theme.colors.text.primary,
      rowHoverBg: theme.colors.background.hover,
      borderColor: theme.colors.border.light,
    },
    
    // 表单组件
    Form: {
      labelColor: theme.colors.text.primary,
      labelFontSize: theme.typography.fontSize.sm,
    },
    
    // 输入框组件
    Input: {
      borderRadius: theme.borderRadius.md,
      paddingBlock: theme.spacing.sm,
      paddingInline: theme.spacing.md,
    },
    
    // 统计数值组件
    Statistic: {
      titleFontSize: theme.typography.fontSize.sm,
      contentFontSize: theme.typography.fontSize.xxl,
      contentFontWeight: theme.typography.fontWeight.bold,
    }
  }
}

export default theme