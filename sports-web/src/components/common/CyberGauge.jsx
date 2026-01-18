import React, { useMemo } from 'react';

// 角度转弧度
const toRad = (deg) => (deg * Math.PI) / 180;

// 计算圆弧路径
const describeArc = (x, y, radius, startAngle, endAngle) => {
    const start = {
        x: x + radius * Math.cos(toRad(startAngle)),
        y: y + radius * Math.sin(toRad(startAngle)),
    };

    const end = {
        x: x + radius * Math.cos(toRad(endAngle)),
        y: y + radius * Math.sin(toRad(endAngle)),
    };

    const largeArcFlag = endAngle - startAngle <= 180 ? '0' : '1';

    return [
        'M', start.x, start.y,
        'A', radius, radius, 0, largeArcFlag, 1, end.x, end.y,
    ].join(' ');
};

const CyberGauge = ({
    percent = 0,
    size = 200,
    title,
    subTitle,
    showPointer = true,
    color, // Optional override
    gapDegree = 60, // 底部开口角度
}) => {
    // 配置
    const cx = size / 2;
    const cy = size / 2;
    const radius = size * 0.4;
    const strokeWidth = size * 0.08;

    // 计算角度范围 (默认底部开口60度，即跨度300度)
    // 0度在3点钟方向，顺时针增加
    // 我们希望开口在下方 (90度方向)
    // Start: 120 (90 + 30)
    // End: 420 (90 + 330) -> 实际是覆盖300度
    const totalAngle = 360 - gapDegree;
    const startAngle = 135; // 左下
    const endAngle = 405;   // 右下

    // 限制百分比 0-100
    const validPercent = Math.min(Math.max(percent, 0), 100);

    // 计算进度结束角度
    const currentAngle = startAngle + (validPercent / 100) * (endAngle - startAngle);

    // 颜色逻辑
    const getColor = (p) => {
        if (color) return color;
        if (p < 60) return { from: '#FF4D4F', to: '#F759AB' }; // Red -> Pink
        if (p < 80) return { from: '#FAAD14', to: '#FFEC3D' }; // Orange -> Yellow
        if (p < 95) return { from: '#1890FF', to: '#36CFC9' }; // Blue -> Cyan
        return { from: '#52C41A', to: '#A0D911' }; // Green -> Lime
    };

    const themeColor = useMemo(() => getColor(validPercent), [validPercent, color]);
    const uniqueId = useMemo(() => Math.random().toString(36).substr(2, 9), []);

    // 底部轨道路径
    const trackPath = describeArc(cx, cy, radius, startAngle, endAngle);

    // 进度路径
    const progressPath = describeArc(cx, cy, radius, startAngle, currentAngle);

    // 指针旋转角度
    const pointerAngle = currentAngle;

    return (
        <div style={{ width: size, height: size, position: 'relative', margin: '0 auto' }}>
            <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`}>
                <defs>
                    <linearGradient id={`grad-${uniqueId}`} x1="0%" y1="0%" x2="100%" y2="0%">
                        <stop offset="0%" stopColor={themeColor.from} />
                        <stop offset="100%" stopColor={themeColor.to} />
                    </linearGradient>
                    <filter id={`glow-${uniqueId}`} x="-50%" y="-50%" width="200%" height="200%">
                        <feGaussianBlur stdDeviation="3" result="coloredBlur" />
                        <feMerge>
                            <feMergeNode in="coloredBlur" />
                            <feMergeNode in="SourceGraphic" />
                        </feMerge>
                    </filter>
                </defs>

                {/* 轨道背景 */}
                <path
                    d={trackPath}
                    fill="none"
                    stroke="#f0f0f0"
                    strokeWidth={strokeWidth}
                    strokeLinecap="round"
                />

                {/* 进度条 (带发光) */}
                <path
                    d={progressPath}
                    fill="none"
                    stroke={`url(#grad-${uniqueId})`}
                    strokeWidth={strokeWidth}
                    strokeLinecap="round"
                    filter={`url(#glow-${uniqueId})`}
                    style={{ transition: 'd 1s ease-in-out' }}
                />

                {/* 指针 */}
                {showPointer && (
                    <g transform={`rotate(${pointerAngle}, ${cx}, ${cy})`} style={{ transition: 'transform 1s cubic-bezier(0.4, 2, 0.55, 0.44)' }}>
                        {/* 指针头 */}
                        <circle cx={cx + radius} cy={cy} r={strokeWidth * 0.6} fill="#fff" stroke={`url(#grad-${uniqueId})`} strokeWidth={2} />
                        {/* 简单的指示线 */}
                        {/* <line x1={cx + radius - 10} y1={cy} x2={cx + radius + 10} y2={cy} stroke="#333" strokeWidth={2} /> */}
                    </g>
                )}

                {/* 中心文字 */}
                <g className="gauge-text">
                    <text x={cx} y={cy - 10} textAnchor="middle" fill="#333" style={{ fontSize: size * 0.2, fontWeight: 'bold' }}>
                        {validPercent}%
                    </text>
                    {title && (
                        <text x={cx} y={cy + size * 0.15} textAnchor="middle" fill="#888" style={{ fontSize: size * 0.1 }}>
                            {title}
                        </text>
                    )}
                    {subTitle && (
                        <text x={cx} y={cy + size * 0.28} textAnchor="middle" fill="#aaa" style={{ fontSize: size * 0.08 }}>
                            {subTitle}
                        </text>
                    )}
                </g>
            </svg>
        </div>
    );
};

export default CyberGauge;
