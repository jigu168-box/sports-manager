// 简单的Node.js后端服务器
const http = require('http');
const url = require('url');

const PORT = 8000;

// 模拟数据存储
let students = [
    {
        id: 1,
        name: '张三',
        gender: 'male',
        age: 7,
        grade: '一年级',
        className: '主校区1班',
        educationId: '20240701001',
        studentId: 'G110106202001010001',
        phone: '13800138001',
        address: '北京市朝阳区',
        status: 'active',
        birthDate: '2017-01-01',
        idCard: '',
        createdAt: '2024-09-01'
    },
    {
        id: 2,
        name: '李四',
        gender: 'female',
        age: 7,
        grade: '一年级',
        className: '主校区1班',
        educationId: '20240701002',
        studentId: 'G110106202001010002',
        phone: '13800138002',
        address: '北京市海淀区',
        status: 'active',
        birthDate: '2017-02-01',
        idCard: '',
        createdAt: '2024-09-01'
    },
    {
        id: 3,
        name: '王五',
        gender: 'male',
        age: 8,
        grade: '二年级',
        className: '主校区2班',
        educationId: '20240701003',
        studentId: 'G110106202001010003',
        phone: '13800138003',
        address: '北京市西城区',
        status: 'active',
        birthDate: '2016-03-01',
        idCard: '',
        createdAt: '2024-09-01'
    }
];

let classes = [
    {
        id: 1,
        grade: '一年级',
        className: '主校区1班',
        coach: '王老师',
        physicalTeacher: '李老师',
        status: 'active',
        description: '一年级主校区1班',
        createdAt: '2024-09-01'
    },
    {
        id: 2,
        grade: '二年级',
        className: '主校区2班',
        coach: '张老师',
        physicalTeacher: '刘老师',
        status: 'active',
        description: '二年级主校区2班',
        createdAt: '2024-09-01'
    }
];

let users = [
    {
        id: 1,
        username: 'admin',
        fullName: '系统管理员',
        email: 'admin@school.com',
        role: 'admin',
        department: '信息中心',
        isActive: true,
        lastLogin: '2026-01-08T10:00:00Z',
        createdAt: '2024-09-01T00:00:00Z'
    },
    {
        id: 2,
        username: 'teacher1',
        fullName: '王老师',
        email: 'teacher1@school.com',
        role: 'teacher',
        department: '体育组',
        isActive: true,
        lastLogin: '2026-01-07T15:30:00Z',
        createdAt: '2024-09-01T00:00:00Z'
    }
];

// 体测记录数据 - 基于真实学生数据
let physicalTestRecords = [
    {
        id: 1,
        studentName: '张三',
        educationId: '20240701001',
        gender: 'male',
        grade: '一年级',
        className: '主校区1班',
        testDate: '2026-01-04',
        schoolYearId: 1,
        schoolYearName: '2025-2026学年',
        testItems: {
            height: 120,
            weight: 25,
            bmi: 17.4,
            vitalCapacity: 1500,
            run50m: 8.5,
            sitAndReach: 15,
            ropeSkipping: 120
        },
        totalScore: 85.2,
        gradeLevel: '良好',
        isApproved: true,
        approvedBy: '管理员',
        approvedTime: '2026-01-04 10:00:00'
    },
    {
        id: 2,
        studentName: '李四',
        educationId: '20240701002',
        gender: 'female',
        grade: '一年级',
        className: '主校区1班',
        testDate: '2026-01-04',
        schoolYearId: 1,
        schoolYearName: '2025-2026学年',
        testItems: {
            height: 115,
            weight: 22,
            bmi: 16.6,
            vitalCapacity: 1400,
            run50m: 9.0,
            sitAndReach: 18,
            ropeSkipping: 110
        },
        totalScore: 82.5,
        gradeLevel: '良好',
        isApproved: true,
        approvedBy: '管理员',
        approvedTime: '2026-01-04 10:00:00'
    },
    {
        id: 3,
        studentName: '王五',
        educationId: '20240701003',
        gender: 'male',
        grade: '二年级',
        className: '主校区2班',
        testDate: '2026-01-04',
        schoolYearId: 1,
        schoolYearName: '2025-2026学年',
        testItems: {
            height: 125,
            weight: 28,
            bmi: 17.9,
            vitalCapacity: 1600,
            run50m: 8.0,
            sitAndReach: 12,
            ropeSkipping: 130
        },
        totalScore: 88.3,
        gradeLevel: '良好',
        isApproved: true,
        approvedBy: '管理员',
        approvedTime: '2026-01-04 10:00:00'
    }
];

// 解析请求体
function parseBody(req) {
    return new Promise((resolve, reject) => {
        let body = '';
        req.on('data', chunk => {
            body += chunk.toString();
        });
        req.on('end', () => {
            try {
                resolve(body ? JSON.parse(body) : {});
            } catch (error) {
                reject(error);
            }
        });
    });
}

// 创建服务器
const server = http.createServer(async (req, res) => {
    // 设置CORS头
    res.setHeader('Access-Control-Allow-Origin', '*');
    res.setHeader('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS');
    res.setHeader('Access-Control-Allow-Headers', 'Content-Type, Authorization');
    res.setHeader('Content-Type', 'application/json');

    // 处理预检请求
    if (req.method === 'OPTIONS') {
        res.writeHead(200);
        res.end();
        return;
    }

    const parsedUrl = url.parse(req.url, true);
    const path = parsedUrl.pathname;
    const query = parsedUrl.query;

    let response;

    try {
        // 路由处理
        if (path === '/') {
            response = {
                message: "体育教学辅助系统API服务",
                status: "running",
                version: "1.0.0",
                backend: "Node.js Enhanced"
            };
        } else if (path === '/health') {
            response = {
                status: "healthy",
                timestamp: new Date().toISOString(),
                nodejs_version: process.version
            };
        } else if (path === '/api/v1/auth/login' && req.method === 'POST') {
            // 用户登录
            const body = await parseBody(req);
            
            // 简单的用户验证（实际应用中应该验证密码）
            const user = users.find(u => u.username === body.username);
            if (user) {
                // 更新最后登录时间
                user.lastLogin = new Date().toISOString();
                
                response = {
                    access_token: "mock_jwt_token_" + Date.now(),
                    token_type: "bearer",
                    user_info: {
                        id: user.id,
                        username: user.username,
                        real_name: user.fullName,
                        email: user.email,
                        role: user.role,
                        status: "active"
                    }
                };
            } else {
                res.writeHead(401);
                response = { detail: "用户名或密码错误" };
            }
        } else if (path === '/api/v1/auth/register' && req.method === 'POST') {
            // 用户注册
            const body = await parseBody(req);
            
            // 检查用户名是否已存在
            const existingUser = users.find(u => u.username === body.username);
            if (existingUser) {
                res.writeHead(400);
                response = { detail: "用户名已存在" };
            } else {
                // 创建新用户
                const newUser = {
                    id: Math.max(...users.map(u => u.id)) + 1,
                    username: body.username,
                    fullName: body.real_name || body.username,
                    email: body.email || '',
                    role: body.role || 'student',
                    department: body.role === 'teacher' ? '体育组' : '学生',
                    isActive: true,
                    lastLogin: null,
                    createdAt: new Date().toISOString()
                };
                
                users.push(newUser);
                
                res.writeHead(201);
                response = {
                    id: newUser.id,
                    username: newUser.username,
                    real_name: newUser.fullName,
                    email: newUser.email,
                    role: newUser.role,
                    status: "active",
                    created_at: newUser.createdAt
                };
            }
        } else if (path === '/api/v1/auth/me' && req.method === 'GET') {
            // 获取当前用户信息
            response = {
                id: 1,
                username: "admin",
                real_name: "系统管理员",
                email: "admin@school.com",
                role: "admin",
                status: "active"
            };
        } else if (path === '/api/v1/students/') {
            if (req.method === 'GET') {
                // 获取学生列表
                const page = parseInt(query.page) || 1;
                const pageSize = parseInt(query.page_size) || 10;
                const startIndex = (page - 1) * pageSize;
                const endIndex = startIndex + pageSize;
                
                let filteredStudents = [...students];
                
                // 搜索过滤
                if (query.name) {
                    filteredStudents = filteredStudents.filter(s => 
                        s.name.includes(query.name)
                    );
                }
                if (query.grade) {
                    filteredStudents = filteredStudents.filter(s => 
                        s.grade === query.grade
                    );
                }
                if (query.className) {
                    filteredStudents = filteredStudents.filter(s => 
                        s.className.includes(query.className)
                    );
                }
                if (query.gender) {
                    filteredStudents = filteredStudents.filter(s => 
                        s.gender === query.gender
                    );
                }
                
                const paginatedStudents = filteredStudents.slice(startIndex, endIndex);
                
                response = {
                    items: paginatedStudents,
                    total: filteredStudents.length,
                    page: page,
                    page_size: pageSize,
                    total_pages: Math.ceil(filteredStudents.length / pageSize)
                };
            } else if (req.method === 'POST') {
                // 创建学生
                const body = await parseBody(req);
                const newStudent = {
                    id: Math.max(...students.map(s => s.id)) + 1,
                    ...body,
                    createdAt: new Date().toISOString().split('T')[0]
                };
                students.push(newStudent);
                response = newStudent;
                res.writeHead(201);
            }
        } else if (path.startsWith('/api/v1/students/') && req.method === 'PUT') {
            // 更新学生
            const studentId = parseInt(path.split('/')[4]);
            const body = await parseBody(req);
            const studentIndex = students.findIndex(s => s.id === studentId);
            
            if (studentIndex !== -1) {
                students[studentIndex] = { ...students[studentIndex], ...body };
                response = students[studentIndex];
            } else {
                res.writeHead(404);
                response = { error: "学生不存在" };
            }
        } else if (path.startsWith('/api/v1/students/') && req.method === 'DELETE') {
            // 删除学生
            const studentId = parseInt(path.split('/')[4]);
            const studentIndex = students.findIndex(s => s.id === studentId);
            
            if (studentIndex !== -1) {
                students.splice(studentIndex, 1);
                response = { message: "学生删除成功" };
            } else {
                res.writeHead(404);
                response = { error: "学生不存在" };
            }
        } else if (path === '/api/v1/classes/') {
            if (req.method === 'GET') {
                // 获取班级列表
                response = {
                    items: classes,
                    total: classes.length
                };
            } else if (req.method === 'POST') {
                // 创建班级
                const body = await parseBody(req);
                const newClass = {
                    id: Math.max(...classes.map(c => c.id)) + 1,
                    ...body,
                    createdAt: new Date().toISOString().split('T')[0]
                };
                classes.push(newClass);
                response = newClass;
                res.writeHead(201);
            }
        } else if (path === '/api/v1/auth/users') {
            if (req.method === 'GET') {
                // 获取用户列表
                const page = parseInt(query.page) || 1;
                const pageSize = parseInt(query.page_size) || 10;
                const startIndex = (page - 1) * pageSize;
                const endIndex = startIndex + pageSize;
                
                const paginatedUsers = users.slice(startIndex, endIndex);
                
                response = {
                    items: paginatedUsers,
                    total: users.length,
                    page: page,
                    page_size: pageSize,
                    total_pages: Math.ceil(users.length / pageSize)
                };
            }
        } else if (path === '/api/v1/physical-test/records') {
            if (req.method === 'GET') {
                // 获取体测记录列表
                const page = parseInt(query.page) || 1;
                const pageSize = parseInt(query.page_size) || 10;
                const startIndex = (page - 1) * pageSize;
                const endIndex = startIndex + pageSize;
                
                let filteredRecords = [...physicalTestRecords];
                
                // 应用过滤器
                if (query.grade) {
                    filteredRecords = filteredRecords.filter(r => r.grade === query.grade);
                }
                if (query.className) {
                    filteredRecords = filteredRecords.filter(r => r.className.includes(query.className));
                }
                if (query.gender) {
                    filteredRecords = filteredRecords.filter(r => r.gender === query.gender);
                }
                if (query.approved !== undefined) {
                    const approved = query.approved === 'true';
                    filteredRecords = filteredRecords.filter(r => r.isApproved === approved);
                }
                
                const paginatedRecords = filteredRecords.slice(startIndex, endIndex);
                
                response = {
                    items: paginatedRecords,
                    total: filteredRecords.length,
                    page: page,
                    page_size: pageSize,
                    total_pages: Math.ceil(filteredRecords.length / pageSize)
                };
            } else if (req.method === 'POST') {
                // 创建体测记录
                const body = await parseBody(req);
                const newRecord = {
                    id: Math.max(...physicalTestRecords.map(r => r.id)) + 1,
                    ...body,
                    isApproved: false,
                    approvedBy: '',
                    approvedTime: '',
                    createdAt: new Date().toISOString()
                };
                physicalTestRecords.push(newRecord);
                response = newRecord;
                res.writeHead(201);
            }
        } else if (path === '/api/v1/physical-test/statistics') {
            if (req.method === 'GET') {
                // 获取体测统计数据
                let filteredRecords = [...physicalTestRecords];
                
                // 应用过滤器
                if (query.grade) {
                    filteredRecords = filteredRecords.filter(r => r.grade === query.grade);
                }
                if (query.className) {
                    filteredRecords = filteredRecords.filter(r => r.className.includes(query.className));
                }
                
                const approvedRecords = filteredRecords.filter(r => r.isApproved);
                const totalRecords = filteredRecords.length;
                
                // 获取对应的真实学生数据
                let relevantStudents = [...students];
                if (query.grade) {
                    relevantStudents = relevantStudents.filter(s => s.grade === query.grade);
                }
                if (query.className) {
                    relevantStudents = relevantStudents.filter(s => s.className.includes(query.className));
                }
                
                const totalStudents = relevantStudents.length;
                const testedStudents = totalRecords;
                const exemptStudents = Math.max(0, totalStudents - testedStudents);
                
                if (totalRecords === 0) {
                    response = {
                        summary: {
                            totalStudents: totalStudents,
                            testedStudents: 0,
                            exemptStudents: exemptStudents,
                            averageScore: 0,
                            excellentRate: 0,
                            goodRate: 0,
                            passRate: 0,
                            failRate: 0
                        },
                        gradeDistribution: [],
                        scoreDistribution: [],
                        gradeComparison: [],
                        genderComparison: [],
                        itemAnalysis: []
                    };
                } else {
                    // 计算各等级人数
                    const excellentCount = approvedRecords.filter(r => r.totalScore >= 90).length;
                    const goodCount = approvedRecords.filter(r => r.totalScore >= 80 && r.totalScore < 90).length;
                    const passCount = approvedRecords.filter(r => r.totalScore >= 60 && r.totalScore < 80).length;
                    const failCount = approvedRecords.filter(r => r.totalScore < 60).length;
                    
                    // 计算平均分
                    const totalScore = approvedRecords.reduce((sum, r) => sum + r.totalScore, 0);
                    const averageScore = approvedRecords.length > 0 ? totalScore / approvedRecords.length : 0;
                    
                    // 总体统计 - 使用真实学生数据
                    const summary = {
                        totalStudents: totalStudents,
                        testedStudents: testedStudents,
                        exemptStudents: exemptStudents,
                        averageScore: Math.round(averageScore * 10) / 10,
                        excellentRate: approvedRecords.length > 0 ? Math.round(excellentCount / approvedRecords.length * 1000) / 10 : 0,
                        goodRate: approvedRecords.length > 0 ? Math.round(goodCount / approvedRecords.length * 1000) / 10 : 0,
                        passRate: approvedRecords.length > 0 ? Math.round(passCount / approvedRecords.length * 1000) / 10 : 0,
                        failRate: approvedRecords.length > 0 ? Math.round(failCount / approvedRecords.length * 1000) / 10 : 0
                    };
                    
                    // 等级分布
                    const gradeDistribution = [
                        { grade: '优秀', count: excellentCount },
                        { grade: '良好', count: goodCount },
                        { grade: '及格', count: passCount },
                        { grade: '不及格', count: failCount }
                    ];
                    
                    // 分数分布
                    const scoreDistribution = [
                        { range: '0-59', count: failCount },
                        { range: '60-69', count: approvedRecords.filter(r => r.totalScore >= 60 && r.totalScore < 70).length },
                        { range: '70-79', count: approvedRecords.filter(r => r.totalScore >= 70 && r.totalScore < 80).length },
                        { range: '80-89', count: approvedRecords.filter(r => r.totalScore >= 80 && r.totalScore < 90).length },
                        { range: '90-100', count: approvedRecords.filter(r => r.totalScore >= 90).length }
                    ];
                    
                    // 年级对比（如果没有指定年级）
                    let gradeComparison = [];
                    if (!query.grade) {
                        const grades = [...new Set(approvedRecords.map(r => r.grade))];
                        gradeComparison = grades.map(g => {
                            const gradeRecords = approvedRecords.filter(r => r.grade === g);
                            const avgScore = gradeRecords.length > 0 ? 
                                gradeRecords.reduce((sum, r) => sum + r.totalScore, 0) / gradeRecords.length : 0;
                            return { grade: g, score: Math.round(avgScore * 10) / 10 };
                        });
                    }
                    
                    // 性别对比
                    const maleRecords = approvedRecords.filter(r => r.gender === 'male');
                    const femaleRecords = approvedRecords.filter(r => r.gender === 'female');
                    
                    const genderComparison = [];
                    if (maleRecords.length > 0) {
                        const maleAvg = maleRecords.reduce((sum, r) => sum + r.totalScore, 0) / maleRecords.length;
                        genderComparison.push({ gender: '男', score: Math.round(maleAvg * 10) / 10 });
                    }
                    if (femaleRecords.length > 0) {
                        const femaleAvg = femaleRecords.reduce((sum, r) => sum + r.totalScore, 0) / femaleRecords.length;
                        genderComparison.push({ gender: '女', score: Math.round(femaleAvg * 10) / 10 });
                    }
                    
                    // 单项分析 - 基于真实测试项目数据计算
                    const itemAnalysis = [];
                    if (approvedRecords.length > 0) {
                        // 计算各项目的真实平均值
                        const itemStats = {
                            '身高': { total: 0, count: 0 },
                            '体重': { total: 0, count: 0 },
                            '肺活量': { total: 0, count: 0 },
                            '50米跑': { total: 0, count: 0 },
                            '坐位体前屈': { total: 0, count: 0 },
                            '一分钟跳绳': { total: 0, count: 0 }
                        };
                        
                        approvedRecords.forEach(record => {
                            if (record.testItems) {
                                if (record.testItems.height) {
                                    itemStats['身高'].total += record.testItems.height;
                                    itemStats['身高'].count++;
                                }
                                if (record.testItems.weight) {
                                    itemStats['体重'].total += record.testItems.weight;
                                    itemStats['体重'].count++;
                                }
                                if (record.testItems.vitalCapacity) {
                                    // 肺活量转换为分数 (简化计算)
                                    const score = Math.min(100, Math.max(60, record.testItems.vitalCapacity / 20));
                                    itemStats['肺活量'].total += score;
                                    itemStats['肺活量'].count++;
                                }
                                if (record.testItems.run50m) {
                                    // 50米跑转换为分数 (时间越短分数越高)
                                    const score = Math.min(100, Math.max(60, 100 - (record.testItems.run50m - 7) * 5));
                                    itemStats['50米跑'].total += score;
                                    itemStats['50米跑'].count++;
                                }
                                if (record.testItems.sitAndReach) {
                                    // 坐位体前屈转换为分数
                                    const score = Math.min(100, Math.max(60, 70 + record.testItems.sitAndReach));
                                    itemStats['坐位体前屈'].total += score;
                                    itemStats['坐位体前屈'].count++;
                                }
                                if (record.testItems.ropeSkipping) {
                                    // 跳绳转换为分数
                                    const score = Math.min(100, Math.max(60, record.testItems.ropeSkipping * 0.7));
                                    itemStats['一分钟跳绳'].total += score;
                                    itemStats['一分钟跳绳'].count++;
                                }
                            }
                        });
                        
                        // 计算各项目平均分
                        Object.keys(itemStats).forEach(item => {
                            const stat = itemStats[item];
                            if (stat.count > 0) {
                                const avgScore = stat.total / stat.count;
                                itemAnalysis.push({
                                    item: item,
                                    score: Math.round(avgScore * 10) / 10
                                });
                            }
                        });
                    }
                    
                    response = {
                        summary,
                        gradeDistribution,
                        scoreDistribution,
                        gradeComparison,
                        genderComparison,
                        itemAnalysis
                    };
                }
            }
        } else if (path === '/api/v1/physical-test/statistics/table') {
            if (req.method === 'GET') {
                // 获取体测统计表格数据
                const grades = ['一年级', '二年级', '三年级', '四年级', '五年级', '六年级'];
                const tableData = [];
                
                for (const grade of grades) {
                    const gradeRecords = physicalTestRecords.filter(r => r.grade === grade);
                    const approvedRecords = gradeRecords.filter(r => r.isApproved);
                    
                    // 获取该年级的真实学生数据
                    const gradeStudents = students.filter(s => s.grade === grade);
                    const totalStudents = gradeStudents.length;
                    const testedStudents = gradeRecords.length;
                    const exemptStudents = Math.max(0, totalStudents - testedStudents);
                    
                    if (approvedRecords.length > 0) {
                        const excellentCount = approvedRecords.filter(r => r.totalScore >= 90).length;
                        const goodCount = approvedRecords.filter(r => r.totalScore >= 80 && r.totalScore < 90).length;
                        const passCount = approvedRecords.filter(r => r.totalScore >= 60 && r.totalScore < 80).length;
                        const failCount = approvedRecords.filter(r => r.totalScore < 60).length;
                        
                        const totalTested = approvedRecords.length;
                        const avgScore = approvedRecords.reduce((sum, r) => sum + r.totalScore, 0) / totalTested;
                        
                        tableData.push({
                            key: grade,
                            grade: grade,
                            totalStudents: totalStudents,
                            testedStudents: testedStudents,
                            exemptStudents: exemptStudents,
                            averageScore: Math.round(avgScore * 10) / 10,
                            excellentRate: `${Math.round(excellentCount / totalTested * 1000) / 10}%`,
                            goodRate: `${Math.round(goodCount / totalTested * 1000) / 10}%`,
                            passRate: `${Math.round(passCount / totalTested * 1000) / 10}%`,
                            failRate: `${Math.round(failCount / totalTested * 1000) / 10}%`
                        });
                    } else {
                        // 没有体测数据的年级，显示真实学生数但无测试数据
                        tableData.push({
                            key: grade,
                            grade: grade,
                            totalStudents: totalStudents,
                            testedStudents: 0,
                            exemptStudents: totalStudents,
                            averageScore: 0,
                            excellentRate: '0%',
                            goodRate: '0%',
                            passRate: '0%',
                            failRate: '0%'
                        });
                    }
                }
                
                response = {
                    items: tableData,
                    total: tableData.length
                };
            }
        } else {
            response = {
                error: "Not Found",
                path: path,
                message: "API端点不存在"
            };
            res.writeHead(404);
        }
    } catch (error) {
        console.error('API错误:', error);
        response = {
            error: "Internal Server Error",
            message: error.message
        };
        res.writeHead(500);
    }

    res.end(JSON.stringify(response, null, 2));
});

// 启动服务器
server.listen(PORT, () => {
    console.log('='.repeat(50));
    console.log('体育教学辅助系统 - Node.js增强后端服务器');
    console.log('='.repeat(50));
    console.log(`Node.js版本: ${process.version}`);
    console.log(`服务器地址: http://localhost:${PORT}`);
    console.log(`健康检查: http://localhost:${PORT}/health`);
    console.log(`API文档: http://localhost:${PORT}/`);
    console.log('');
    console.log('支持的API端点:');
    console.log('  GET  /api/v1/students/     - 获取学生列表');
    console.log('  POST /api/v1/students/     - 创建学生');
    console.log('  PUT  /api/v1/students/:id  - 更新学生');
    console.log('  DELETE /api/v1/students/:id - 删除学生');
    console.log('  GET  /api/v1/classes/      - 获取班级列表');
    console.log('  POST /api/v1/classes/      - 创建班级');
    console.log('  GET  /api/v1/auth/users    - 获取用户列表');
    console.log('  POST /api/v1/auth/login    - 用户登录');
    console.log('  GET  /api/v1/physical-test/records - 获取体测记录');
    console.log('  POST /api/v1/physical-test/records - 创建体测记录');
    console.log('  GET  /api/v1/physical-test/statistics - 获取体测统计');
    console.log('  GET  /api/v1/physical-test/statistics/table - 获取统计表格');
    console.log('');
    console.log('按 Ctrl+C 停止服务器');
    console.log('='.repeat(50));
});

// 错误处理
server.on('error', (err) => {
    console.error('服务器错误:', err);
});

process.on('SIGINT', () => {
    console.log('\n服务器正在关闭...');
    server.close(() => {
        console.log('服务器已停止');
        process.exit(0);
    });
});