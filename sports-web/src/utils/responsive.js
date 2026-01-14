// 响应式工具函数
// 响应式断点
export const breakpoints = {
  xs: 576,
  sm: 768,
  md: 992,
  lg: 1200,
  xl: 1600,
};

// 获取当前屏幕尺寸类型
export const getScreenSize = () => {
  const width = window.innerWidth;
  if (width < breakpoints.xs) return 'xs';
  if (width < breakpoints.sm) return 'sm';
  if (width < breakpoints.md) return 'md';
  if (width < breakpoints.lg) return 'lg';
  return 'xl';
};

// 响应式表格配置
export const getTableScroll = () => {
  const screenSize = getScreenSize();
  const scrollConfig = {
    xs: { x: 600, y: 'calc(100vh - 220px)' },
    sm: { x: 800, y: 'calc(100vh - 240px)' },
    md: { x: 1200, y: 'calc(100vh - 280px)' },
    lg: { x: 1400, y: 'calc(100vh - 300px)' },
    xl: { x: 1600, y: 'calc(100vh - 320px)' },
  };
  return scrollConfig[screenSize];
};

// 响应式栅格配置
export const getResponsiveCol = (config) => {
  const { xs = 24, sm = 12, md = 8, lg = 6, xl = 4 } = config;
  return { xs, sm, md, lg, xl };
};

// 响应式间距配置
export const getResponsiveGutter = () => {
  const screenSize = getScreenSize();
  const gutterConfig = {
    xs: [8, 8],
    sm: [12, 12],
    md: [16, 16],
    lg: [20, 20],
    xl: [24, 24],
  };
  return gutterConfig[screenSize];
};

// 响应式Modal宽度
export const getModalWidth = (defaultWidth = 700) => {
  const screenSize = getScreenSize();
  if (screenSize === 'xs') return '95%';
  if (screenSize === 'sm') return '85%';
  if (screenSize === 'md') return '75%';
  return defaultWidth;
};

// 响应式表单布局
export const getFormItemLayout = () => {
  const screenSize = getScreenSize();
  if (screenSize === 'xs' || screenSize === 'sm') {
    return {
      labelCol: { span: 24 },
      wrapperCol: { span: 24 },
    };
  }
  return {
    labelCol: { span: 6 },
    wrapperCol: { span: 18 },
  };
};

// 自定义Hook：使用响应式
export const useResponsive = () => {
  const [screenSize, setScreenSize] = useState(getScreenSize());

  useEffect(() => {
    const handleResize = () => {
      setScreenSize(getScreenSize());
    };

    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  return {
    screenSize,
    isXs: screenSize === 'xs',
    isSm: screenSize === 'sm',
    isMd: screenSize === 'md',
    isLg: screenSize === 'lg',
    isXl: screenSize === 'xl',
    isMobile: screenSize === 'xs' || screenSize === 'sm',
    isTablet: screenSize === 'md',
    isDesktop: screenSize === 'lg' || screenSize === 'xl',
  };
};
