import React, { useState, useEffect, useCallback } from 'react';
import dayjs from 'dayjs';
import { Row, Col, Typography, Button, Space, message } from 'antd';
import { ReloadOutlined, FullscreenOutlined, FullscreenExitOutlined, RadarChartOutlined } from '@ant-design/icons';
import { dashboardService } from '../../../services/dashboardService';
import OverviewCards from './OverviewCards';
import CurrentSchedule from './CurrentSchedule';
import RecentResults from './RecentResults';
import StandingsTable from './StandingsTable';
import BroadcastStrip from '../Common/BroadcastStrip';
import './Dashboard.css';

const { Title, Text } = Typography;

const SportsMeetDashboard = () => {
  const [loading, setLoading] = useState(false);
  const [data, setData] = useState({
    overview: {},
    currentSchedule: {},
    recentResults: [],
    standings: []
  });

  const [activeMeetId, setActiveMeetId] = useState(1);
  const [isFullScreen, setIsFullScreen] = useState(false);
  const [autoRefresh, setAutoRefresh] = useState(true); // 默认开启轮询演示
  const [currentTime, setCurrentTime] = useState(dayjs().format('YYYY-MM-DD HH:mm:ss'));

  // 时钟更新
  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentTime(dayjs().format('YYYY-MM-DD HH:mm:ss'));
    }, 1000);
    return () => clearInterval(timer);
  }, []);

  // 获取数据函数
  const fetchDashboardData = useCallback(async () => {
    if (!activeMeetId) return;

    setLoading(true);
    try {
      const [overview, schedule, results, standings] = await Promise.all([
        dashboardService.getOverview(activeMeetId),
        dashboardService.getCurrentSchedule(activeMeetId),
        dashboardService.getRecentResults(activeMeetId),
        dashboardService.getStandings(activeMeetId)
      ]);

      setData({
        overview,
        currentSchedule: schedule,
        recentResults: results,
        standings
      });
    } catch (error) {
      console.error("Dashboard fetch error:", error);
      message.error("获取仪表盘数据失败");
    } finally {
      setTimeout(() => setLoading(false), 1000); // 额外延迟让加载状态可见，更具科技感
    }
  }, [activeMeetId]);

  // 全屏监听
  useEffect(() => {
    const handleFullScreenChange = () => {
      setIsFullScreen(!!document.fullscreenElement);
    };
    document.addEventListener('fullscreenchange', handleFullScreenChange);
    return () => document.removeEventListener('fullscreenchange', handleFullScreenChange);
  }, []);

  // 初始加载
  useEffect(() => {
    fetchDashboardData();
  }, [fetchDashboardData]);

  // 自动刷新逻辑
  useEffect(() => {
    let interval;
    if (autoRefresh) {
      interval = setInterval(fetchDashboardData, 30000); // 30秒刷新一次
    }
    return () => clearInterval(interval);
  }, [autoRefresh, fetchDashboardData]);

  // 全屏切换
  const toggleFullScreen = () => {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen().catch(e => {
        message.error(`无法进入全屏: ${e.message}`);
      });
    } else {
      if (document.exitFullscreen) {
        document.exitFullscreen();
      }
    }
  };

  return (
    <div className={`dashboard-container ${isFullScreen ? 'fullscreen-active' : ''}`}>
      {/* 活跃状态指示器 */}
      {autoRefresh && (
        <div className="data-syncing">
          <div className="pulse-dot"></div>
          <Text style={{ color: '#00f2ff', fontSize: '12px' }}>实时数据同步中</Text>
        </div>
      )}

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24, position: 'relative', zIndex: 10 }}>
        <div>
          <Text className="db-statistic-title" style={{ display: 'block', marginBottom: 4, fontSize: '14px', letterSpacing: '1px', opacity: 0.8 }}>
            {data.overview?.school_name || ''}
          </Text>
          <Title level={isFullScreen ? 1 : 2} className="db-title" style={{ margin: 0 }}>
            {data.overview?.sports_meet_name || '赛事指挥舱'}
          </Title>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: '12px' }}>
          <Space size="middle">
            <Button
              ghost
              icon={<ReloadOutlined spin={loading} />}
              onClick={fetchDashboardData}
              style={{ color: '#00f2ff', borderColor: '#00f2ff' }}
            >
              强制刷新
            </Button>
            <Button
              type={autoRefresh ? 'primary' : 'default'}
              ghost={!autoRefresh}
              icon={<RadarChartOutlined />}
              onClick={() => setAutoRefresh(!autoRefresh)}
              style={autoRefresh ? { background: 'rgba(0, 242, 255, 0.2)', color: '#00f2ff', borderColor: '#00f2ff' } : { color: '#a0a0c0' }}
            >
              {autoRefresh ? '轮询中' : '静态模式'}
            </Button>
            <Button
              ghost
              icon={isFullScreen ? <FullscreenExitOutlined /> : <FullscreenOutlined />}
              onClick={toggleFullScreen}
              style={{ color: '#00f2ff', borderColor: '#00f2ff' }}
            >
              {isFullScreen ? '退出全屏' : '进入大屏模式'}
            </Button>
          </Space>

          <div className="dashboard-clock" style={{
            fontFamily: "'Digital-7', monospace",
            fontSize: isFullScreen ? '36px' : '28px',
            color: '#00f2ff',
            fontWeight: 'bold',
            textShadow: '0 0 10px rgba(0, 242, 255, 0.4)',
            letterSpacing: '2px',
            lineHeight: 1
          }}>
            {currentTime}
          </div>
        </div>
      </div>

      <div style={{ position: 'relative', zIndex: 1 }}>
        {/* 0. 广播公告条 */}
        <div style={{ marginBottom: 24 }}>
          <BroadcastStrip sportsMeetId={activeMeetId} target="big_screen" />
        </div>

        {/* 1. 总览卡片 */}
        <div style={{ marginBottom: 32 }}>
          <OverviewCards data={data.overview} loading={loading} />
        </div>

        <Row gutter={[32, 32]} style={{ alignItems: 'stretch' }}>
          {/* 2. 当前赛程 */}
          <Col xs={24} lg={8} style={{ display: 'flex', flexDirection: 'column' }}>
            <div style={{ flex: 1, position: 'relative' }}>
              <CurrentSchedule data={data.currentSchedule} loading={loading} />
            </div>
          </Col>

          {/* 3. 最新战报 */}
          <Col xs={24} lg={8} style={{ display: 'flex', flexDirection: 'column' }}>
            <div style={{ flex: 1, position: 'relative' }}>
              <RecentResults data={data.recentResults} loading={loading} />
            </div>
          </Col>

          {/* 4. 积分榜 */}
          <Col xs={24} lg={8} style={{ display: 'flex', flexDirection: 'column' }}>
            <div style={{ flex: 1, position: 'relative' }}>
              <StandingsTable data={data.standings} loading={loading} />
            </div>
          </Col>
        </Row>
      </div>

      {/* 底部装饰线 */}
      <div style={{
        marginTop: 40,
        borderTop: '1px solid rgba(0, 242, 255, 0.1)',
        paddingTop: 16,
        textAlign: 'center',
        opacity: 0.5
      }}>
        <Text style={{ color: '#a0a0c0', fontSize: '10px', letterSpacing: '4px' }}>
          系统运行正常 // 实时安全等级 4 // {new Date().toLocaleTimeString()}
        </Text>
      </div>
    </div>
  );
};

export default SportsMeetDashboard;
