import React from 'react';
import MobileRefereeStation from '../../components/SportsMeet/Referee/MobileRefereeStation';

const MobileRefereePage = () => {
    // 移动端专用页面，不套用 MainLayout 的导航栏
    // 这是一个全屏独立页面
    return (
        <div className="mobile-page-wrapper">
            <MobileRefereeStation />
        </div>
    );
};

export default MobileRefereePage;
