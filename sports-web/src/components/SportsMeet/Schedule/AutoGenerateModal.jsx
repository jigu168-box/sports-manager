import React, { useState, useEffect } from 'react';
import { Modal, Form, Select, DatePicker, InputNumber, Button, message, Steps, Alert } from 'antd';
import { scheduleService } from '../../../services/scheduleService';
import dayjs from 'dayjs';

const { Option } = Select;
const { Step } = Steps;

const AutoGenerateModal = ({ visible, onCancel, onSuccess, events = [], sportsMeetId, initialEventId }) => {
    const [currentStep, setCurrentStep] = useState(0);
    const [loading, setLoading] = useState(false);
    const [form] = Form.useForm();

    // 重置状态
    useEffect(() => {
        if (visible) {
            setCurrentStep(0);
            form.resetFields();
        }
    }, [visible, form]);

    const handleNext = async () => {
        try {
            if (currentStep === 0) {
                // 验证表单并获取预览数据 (实际上 generate-next-round 接口目前是直接生成的，
                // 如果后端支持 preview=true 参数最好，这里假设直接调用就是生成，或者我们分两步：
                // 1. 选项目填参数 2. 确认生成。
                // 由于后端 crud logic 比较复杂，我们先做简单版：配置 -> 提交 -> 显示结果)

                await form.validateFields();
                // 进入确认步骤
                setCurrentStep(1);
            } else {
                // 提交生成请求
                await handleSubmit();
            }
        } catch (error) {
            console.error(error);
        }
    };

    const handleSubmit = async () => {
        setLoading(true);
        const values = form.getFieldsValue();

        try {
            const payload = {
                sports_meet_id: sportsMeetId,
                event_id: values.event_id,
                scheduled_date: values.scheduled_date.format('YYYY-MM-DD'),
                scheduled_time: values.scheduled_time.format('HH:mm:ss'),
                venue: values.venue,
                qualified_count: values.qualified_count
            };

            const result = await scheduleService.generateNextRound(payload);
            message.success(`成功生成 ${result.schedule_created_count || 0} 个赛程，${result.registrations_created_count || 0} 人晋级`);
            onSuccess();
        } catch (error) {
            console.error(error);
            message.error(error.response?.data?.detail || '生成失败');
        } finally {
            setLoading(false);
        }
    };

    return (
        <Modal
            title="自动生成下一轮赛程 (决赛)"
            open={visible}
            onCancel={onCancel}
            footer={[
                <Button key="cancel" onClick={onCancel}>取消</Button>,
                <Button
                    key="submit"
                    type="primary"
                    loading={loading}
                    onClick={handleNext}
                >
                    {currentStep === 0 ? '下一步' : '开始生成'}
                </Button>
            ]}
            width={600}
        >
            <Steps current={currentStep} style={{ marginBottom: 24 }}>
                <Step title="配置参数" />
                <Step title="确认生成" />
            </Steps>

            {currentStep === 0 && (
                <Form
                    form={form}
                    layout="vertical"
                    initialValues={{
                        qualified_count: 8,
                        scheduled_date: dayjs(),
                        event_id: initialEventId
                    }}
                >
                    <Alert
                        message="说明"
                        description="此功能将根据预赛成绩自动计算排名，选取前N名晋级，并创建决赛赛程。"
                        type="info"
                        showIcon
                        style={{ marginBottom: 24 }}
                    />

                    <Form.Item
                        name="event_id"
                        label="选择项目 (必须已完成预赛)"
                        rules={[{ required: true, message: '请选择项目' }]}
                    >
                        <Select
                            placeholder="选择一个项目"
                            showSearch
                            optionFilterProp="children"
                        >
                            {events.map(evt => (
                                <Option key={evt.id} value={evt.id}>{evt.name} ({evt.gender === 'male' ? '男' : '女'})</Option>
                            ))}
                        </Select>
                    </Form.Item>

                    <Form.Item
                        name="qualified_count"
                        label="晋级人数 (决赛名额)"
                        rules={[{ required: true, message: '请输入晋级人数' }]}
                    >
                        <InputNumber min={1} max={50} style={{ width: '100%' }} />
                    </Form.Item>

                    <Form.Item
                        name="venue"
                        label="决赛场地"
                        rules={[{ required: true, message: '请输入场地' }]}
                    >
                        <Select placeholder="选择或输入场地" mode="tags">
                            <Option value="田径场跑道">田径场跑道</Option>
                            <Option value="跳远沙坑">跳远沙坑</Option>
                            <Option value="投掷区">投掷区</Option>
                        </Select>
                    </Form.Item>

                    <Form.Item label="日期时间" style={{ marginBottom: 0 }}>
                        <Form.Item
                            name="scheduled_date"
                            rules={[{ required: true }]}
                            style={{ display: 'inline-block', width: 'calc(50% - 8px)' }}
                        >
                            <DatePicker placeholder="选择日期" style={{ width: '100%' }} />
                        </Form.Item>
                        <Form.Item
                            name="scheduled_time"
                            rules={[{ required: true }]}
                            style={{ display: 'inline-block', width: 'calc(50% - 8px)', margin: '0 0 0 16px' }}
                        >
                            <DatePicker picker="time" placeholder="选择时间" style={{ width: '100%' }} />
                        </Form.Item>
                    </Form.Item>
                </Form>
            )}

            {currentStep === 1 && (
                <div>
                    <Alert
                        message="即将执行以下操作"
                        description={
                            <ul style={{ margin: 0, paddingLeft: 20 }}>
                                <li>统计该项目所有预赛成绩</li>
                                <li>按成绩排序选取前 {form.getFieldValue('qualified_count')} 名</li>
                                <li>创建一个名为 "决赛" 的新赛程</li>
                                <li>将晋级选手自动添加到决赛名单中</li>
                            </ul>
                        }
                        type="warning"
                        showIcon
                        style={{ marginBottom: 24 }}
                    />
                    <p>确认无误后请点击“开始生成”。</p>
                </div>
            )}
        </Modal>
    );
};

export default AutoGenerateModal;
