import React, { useState, useEffect, useRef, useMemo } from 'react';
import { Card, Tabs, Button, message, Space, Typography, Badge } from 'antd';
import { PrinterOutlined, ReloadOutlined, FileSearchOutlined, TableOutlined, TrophyOutlined, GlobalOutlined } from '@ant-design/icons';
import { useSelector, useDispatch } from 'react-redux';
import { fetchSportsMeets, fetchEventsV2, fetchVenuesV2 } from '../../store/sportsMeetSlice';
import { reportService } from '../../services/reportService';
import MedalTableReport from '../../components/SportsMeet/Reports/MedalTableReport';
import OfficialResultsReport from '../../components/SportsMeet/Reports/OfficialResultsReport';
import MasterScheduleReport from '../../components/SportsMeet/Reports/MasterScheduleReport';
import StartListReport from '../../components/SportsMeet/Reports/StartListReport';
import LivePromotionPoster from '../../components/SportsMeet/Reports/LivePromotionPoster';
import { useReactToPrint } from 'react-to-print';

const { Title, Text } = Typography;

const ReportGenerationPageV2 = () => {
    const dispatch = useDispatch();
    const [activeTab, setActiveTab] = useState('medal');
    const [loading, setLoading] = useState(false);

    // 报表数据状态
    const [medalData, setMedalData] = useState([]);
    const [resultsBookData, setResultsBookData] = useState([]);
    const [programSchedules, setProgramSchedules] = useState([]);

    const [sportsMeetId] = useState(1); // TODO: From Context

    // 从 Redux 获取基础数据用于秩序册/分道单组件
    const { sportsMeets, events, venues } = useSelector(state => state.sportsMeet || {});

    const sportsMeetMap = useMemo(() => {
        const map = {};
        (sportsMeets?.items || []).forEach(m => map[m.id] = m);
        return map;
    }, [sportsMeets]);

    const eventMap = useMemo(() => {
        const map = {};
        (events?.items || []).forEach(e => map[e.id] = e);
        return map;
    }, [events]);

    const currentMeet = sportsMeetMap[sportsMeetId];

    const componentRef = useRef();

    const handlePrint = useReactToPrint({
        contentRef: componentRef,
        documentTitle: `Report-${activeTab}-${new Date().toISOString().slice(0, 10)}`,
    });

    const loadData = async () => {
        if (!sportsMeetId) return;
        setLoading(true);
        try {
            if (activeTab === 'medal') {
                const data = await reportService.getStandings(sportsMeetId);
                setMedalData(data.rankings || []);
            } else if (activeTab === 'result') {
                const data = await reportService.getResultsBook(sportsMeetId);
                setResultsBookData(data.grades || []);
            } else if (activeTab === 'program' || activeTab === 'startlist') {
                const data = await reportService.getProgramData(sportsMeetId);
                setProgramSchedules(data.schedules || []);
            }
        } catch (error) {
            console.error(error);
            message.error('加载数据失败: ' + (error.response?.data?.detail || error.message));
        } finally {
            setLoading(false);
        }
    };

    // 初始化基础数据
    useEffect(() => {
        dispatch(fetchSportsMeets());
        dispatch(fetchEventsV2({ meetId: sportsMeetId }));
        dispatch(fetchVenuesV2({ meetId: sportsMeetId }));
    }, [dispatch, sportsMeetId]);

    useEffect(() => {
        loadData();
    }, [activeTab, sportsMeetId]);

    const tabItems = [
        {
            key: 'medal',
            label: <span><TrophyOutlined /> 团体积分榜</span>,
            children: null
        },
        {
            key: 'result',
            label: <span><FileSearchOutlined /> 官方成绩册</span>,
            children: null
        },
        {
            key: 'program',
            label: <span><TableOutlined /> 赛事日程表</span>,
            children: null
        },
        {
            key: 'startlist',
            label: <span><PrinterOutlined /> 分道检录单</span>,
            children: null
        },
        {
            key: 'live_poster',
            label: <span><GlobalOutlined /> 直播间海报</span>,
            children: null
        },
    ];

    return (
        <div style={{ padding: '0 12px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
                <div>
                    <Title level={2} style={{ margin: 0 }}>报表中心</Title>
                    <Text type="secondary">{currentMeet?.name || '正在加载运动会...'}</Text>
                </div>
                <Space>
                    <Button icon={<ReloadOutlined />} onClick={loadData} loading={loading}>刷新</Button>
                    <Button type="primary" icon={<PrinterOutlined />} onClick={() => handlePrint()}>打印报表</Button>
                </Space>
            </div>

            <Card>
                <Tabs
                    activeKey={activeTab}
                    onChange={setActiveTab}
                    items={tabItems}
                    style={{ marginBottom: 20 }}
                />

                {/* 预览区域 */}
                <div
                    ref={componentRef}
                    style={{
                        padding: '40px 20px',
                        background: 'white',
                        minHeight: 600,
                        boxShadow: '0 0 10px rgba(0,0,0,0.05)',
                        border: '1px solid #f0f0f0'
                    }}
                >
                    {activeTab === 'medal' && (
                        <MedalTableReport
                            data={medalData}
                            sportsMeetName={currentMeet?.name}
                        />
                    )}

                    {activeTab === 'result' && (
                        <OfficialResultsReport
                            data={resultsBookData}
                            sportsMeetName={currentMeet?.name}
                        />
                    )}

                    {activeTab === 'program' && (
                        <MasterScheduleReport
                            schedules={programSchedules}
                            sportsMeetMap={sportsMeetMap}
                            eventMap={eventMap}
                        />
                    )}

                    {activeTab === 'startlist' && (
                        <StartListReport
                            schedules={programSchedules}
                            sportsMeetMap={sportsMeetMap}
                            eventMap={eventMap}
                            venueList={venues?.items || []}
                            config={{}} // 传递默认配置
                        />
                    )}

                    {activeTab === 'live_poster' && (
                        <LivePromotionPoster
                            sportsMeetId={sportsMeetId}
                            sportsMeetName={currentMeet?.name}
                        />
                    )}
                </div>
            </Card>

            {/* 打印样式补丁：确保 A4 纸张下的显示效果 */}
            <style>{`
                @media print {
                    body { background: white !important; }
                    .ant-card { border: none !important; }
                    .ant-card-body { padding: 0 !important; }
                    .ant-tabs, .ant-btn, .ant-typography-secondary { display: none !important; }
                    .print-area { width: 100% !important; margin: 0 !important; padding: 0 !important; }
                    @page { size: auto; margin: 15mm; }
                }
            `}</style>
        </div>
    );
};

export default ReportGenerationPageV2;
