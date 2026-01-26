import React, { useEffect } from 'react';
import { Modal, Form, Select, DatePicker, InputNumber, Input, Row, Col } from 'antd';
import dayjs from 'dayjs';

const { Option } = Select;
const { TextArea } = Input;

const ScheduleForm = ({ visible, onCancel, onSubmit, initialValues, loading, events = [] }) => {
    const [form] = Form.useForm();

    useEffect(() => {
        if (visible) {
            if (initialValues) {
                form.setFieldsValue({
                    ...initialValues,
                    scheduled_date: initialValues.scheduled_date ? dayjs(initialValues.scheduled_date) : null,
                    scheduled_time: initialValues.scheduled_time ? dayjs(initialValues.scheduled_time) : null,
                });
            } else {
                form.resetFields();
            }
        }
    }, [visible, initialValues, form]);

    const handleOk = async () => {
        try {
            const values = await form.validateFields();
            // 格式化时间
            const formattedValues = {
                ...values,
                scheduled_date: values.scheduled_date.format('YYYY-MM-DD'),
                scheduled_time: values.scheduled_time.format('HH:mm:ss'), // API needs datetime or time string? Check logic. Usually full ISO or time string.
                // Assuming backend handles ISO str or just simple time str. Let's pass ISO string or time string depending on backend.
                // Looking at backend `ScheduleBase`, it expects `scheduled_time: datetime`. 
                // So we should construct a full datetime or pass string that pydantic parses.
                // Ideally: Combine date and time to full ISO string for `scheduled_time` field?
                // Wait, models.py says: `scheduled_date = Column(Date)`, `scheduled_time = Column(DateTime)`.
                // Usually frontend sends them separately. Let's send what the form produces, ensuring Pydantic can parse.
                // If `scheduled_time` expects DateTime, we should better send a full ISO string of that date+time.
            };

            // Fix time: make it a full datetime on that day
            const d = values.scheduled_date;
            const t = values.scheduled_time;
            const fullTime = d.hour(t.hour()).minute(t.minute()).second(t.second());
            formattedValues.scheduled_time = fullTime.format();

            onSubmit(formattedValues);
        } catch (error) {
            console.log('Validate Failed:', error);
        }
    };

    return (
        <Modal
            title={initialValues ? "编辑赛程" : "新建赛程"}
            open={visible}
            onCancel={onCancel}
            onOk={handleOk}
            confirmLoading={loading}
            width={700}
        >
            <Form
                form={form}
                layout="vertical"
                initialValues={{
                    round_name: '预赛',
                    status: 'scheduled',
                    estimated_duration: 30
                }}
            >
                <Row gutter={16}>
                    <Col span={12}>
                        <Form.Item
                            name="event_id"
                            label="比赛项目"
                            rules={[{ required: true, message: '请选择项目' }]}
                        >
                            <Select placeholder="选择项目" showSearch optionFilterProp="children" disabled={!!initialValues}>
                                {events.map(evt => (
                                    <Option key={evt.id} value={evt.id}>{evt.name} ({evt.gender === 'male' ? '男' : '女'})</Option>
                                ))}
                            </Select>
                        </Form.Item>
                    </Col>
                    <Col span={12}>
                        <Form.Item
                            name="round_name"
                            label="轮次名称"
                            rules={[{ required: true }]}
                        >
                            <Select>
                                <Option value="预赛">预赛</Option>
                                <Option value="半决赛">半决赛</Option>
                                <Option value="决赛">决赛</Option>
                            </Select>
                        </Form.Item>
                    </Col>
                </Row>

                <Row gutter={16}>
                    <Col span={8}>
                        <Form.Item
                            name="group_name"
                            label="分组名称"
                        >
                            <Input placeholder="例如: 第一组" />
                        </Form.Item>
                    </Col>
                    <Col span={8}>
                        <Form.Item
                            name="heat_number"
                            label="组号 (Heat)"
                        >
                            <InputNumber min={1} style={{ width: '100%' }} />
                        </Form.Item>
                    </Col>
                    <Col span={8}>
                        <Form.Item
                            name="status"
                            label="状态"
                        >
                            <Select>
                                <Option value="scheduled">未开始</Option>
                                <Option value="ongoing">进行中</Option>
                                <Option value="completed">已结束</Option>
                            </Select>
                        </Form.Item>
                    </Col>
                </Row>

                <Row gutter={16}>
                    <Col span={8}>
                        <Form.Item
                            name="scheduled_date"
                            label="日期"
                            rules={[{ required: true }]}
                        >
                            <DatePicker style={{ width: '100%' }} />
                        </Form.Item>
                    </Col>
                    <Col span={8}>
                        <Form.Item
                            name="scheduled_time"
                            label="时间"
                            rules={[{ required: true }]}
                        >
                            <DatePicker picker="time" style={{ width: '100%' }} />
                        </Form.Item>
                    </Col>
                    <Col span={8}>
                        <Form.Item
                            name="venue"
                            label="场地"
                            rules={[{ required: true }]}
                        >
                            <Select placeholder="选择或输入" mode="tags">
                                <Option value="田径场">田径场</Option>
                                <Option value="跳远坑">跳远坑</Option>
                            </Select>
                        </Form.Item>
                    </Col>
                </Row>

                <Form.Item name="notes" label="备注">
                    <TextArea rows={2} />
                </Form.Item>
            </Form>
        </Modal>
    );
};

export default ScheduleForm;
