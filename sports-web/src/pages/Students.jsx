// 学生管理页面
import { useEffect, useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import {
  Table, Button, Space, message, Modal, Form, Input, Select,
  Tag, Row, Col, Upload, DatePicker, Card, Typography, Progress, Radio, Alert, Divider
} from 'antd'
import {
  PlusOutlined, EditOutlined, DeleteOutlined,
  ReloadOutlined, SearchOutlined, UploadOutlined, DownloadOutlined,
  ClearOutlined, ExclamationCircleOutlined
} from '@ant-design/icons'
import dayjs from 'dayjs'
import * as XLSX from 'xlsx'

// Redux actions
import {
  fetchStudents, createStudent, updateStudent, deleteStudent,
  deleteAllStudents, permanentlyDeleteAllStudents,
  setSelectedStudent, clearStudentsError, fetchClasses
} from '../store/dataSlice'
import { academicService } from '../services'
import { AcademicYearSelector } from '../components/common'
import { useAcademicYear } from '../contexts'

const { Option } = Select
const { TextArea } = Input

// 年级代码到年级名称的映射
const getGradeName = (gradeCode) => {
  const gradeMap = {
    '11': '一年级', '12': '二年级', '13': '三年级',
    '14': '四年级', '15': '五年级', '16': '六年级',
    '21': '初一', '22': '初二', '23': '初三',
    '31': '高一', '32': '高二', '33': '高三'
  }
  return gradeMap[gradeCode] || `年级${gradeCode}`
}

// 解析班级编码的工具函数
const parseClassCode = (code) => {
  if (!code || code.length !== 5) return code

  const gradeCode = code.substring(0, 2)
  const campusCode = code.substring(2, 4)
  const classNumber = code.substring(4, 5)

  const gradeMap = {
    '11': '一年级', '12': '二年级', '13': '三年级',
    '14': '四年级', '15': '五年级', '16': '六年级',
    '21': '初一', '22': '初二', '23': '初三',
    '31': '高一', '32': '高二', '33': '高三'
  }

  const campusMap = {
    '01': '主校区',
    '02': '分校区'
  }

  const grade = gradeMap[gradeCode] || gradeCode
  const campus = campusMap[campusCode] || '校区'
  const classNum = classNumber + '班'

  return {
    grade,
    campus,
    classNum,
    shortName: `${campus}${classNum}`,        // 用于班级列显示：主校区1班
    fullName: `${grade}${campus}${classNum}`  // 用于选择器显示：一年级主校区1班
  }
}

// 从身份证号提取籍贯信息
const extractOriginFromIdCard = (idCard) => {
  if (!idCard || idCard.length < 6) return '未知'

  // 身份证前6位地区代码映射表（部分常见地区）
  const regionMap = {
    '110000': '北京市',
    '110100': '北京市',
    '110101': '北京市东城区',
    '110102': '北京市西城区',
    '110105': '北京市朝阳区',
    '110106': '北京市丰台区',
    '110107': '北京市石景山区',
    '110108': '北京市海淀区',
    '110109': '北京市门头沟区',
    '110111': '北京市房山区',
    '110112': '北京市通州区',
    '110113': '北京市顺义区',
    '110114': '北京市昌平区',
    '110115': '北京市大兴区',
    '110116': '北京市怀柔区',
    '110117': '北京市平谷区',
    '110118': '北京市密云区',
    '110119': '北京市延庆区',

    '120000': '天津市',
    '120100': '天津市',
    '120101': '天津市和平区',
    '120102': '天津市河东区',
    '120103': '天津市河西区',
    '120104': '天津市南开区',
    '120105': '天津市河北区',
    '120106': '天津市红桥区',
    '120110': '天津市东丽区',
    '120111': '天津市西青区',
    '120112': '天津市津南区',
    '120113': '天津市北辰区',
    '120114': '天津市武清区',
    '120115': '天津市宝坻区',
    '120116': '天津市滨海新区',
    '120117': '天津市宁河区',
    '120118': '天津市静海区',
    '120119': '天津市蓟州区',

    '130000': '河北省',
    '130100': '河北省石家庄市',
    '130200': '河北省唐山市',
    '130300': '河北省秦皇岛市',
    '130400': '河北省邯郸市',
    '130500': '河北省邢台市',
    '130600': '河北省保定市',
    '130700': '河北省张家口市',
    '130800': '河北省承德市',
    '130900': '河北省沧州市',
    '131000': '河北省廊坊市',
    '131100': '河北省衡水市',

    '140000': '山西省',
    '140100': '山西省太原市',
    '140200': '山西省大同市',
    '140300': '山西省阳泉市',
    '140400': '山西省长治市',
    '140500': '山西省晋城市',
    '140600': '山西省朔州市',
    '140700': '山西省晋中市',
    '140800': '山西省运城市',
    '140900': '山西省忻州市',
    '141000': '山西省临汾市',
    '141100': '山西省吕梁市',

    '150000': '内蒙古自治区',
    '150100': '内蒙古呼和浩特市',
    '150200': '内蒙古包头市',
    '150300': '内蒙古乌海市',
    '150400': '内蒙古赤峰市',
    '150500': '内蒙古通辽市',
    '150600': '内蒙古鄂尔多斯市',
    '150700': '内蒙古呼伦贝尔市',
    '150800': '内蒙古巴彦淖尔市',
    '150900': '内蒙古乌兰察布市',

    '210000': '辽宁省',
    '210100': '辽宁省沈阳市',
    '210200': '辽宁省大连市',
    '210300': '辽宁省鞍山市',
    '210400': '辽宁省抚顺市',
    '210500': '辽宁省本溪市',
    '210600': '辽宁省丹东市',
    '210700': '辽宁省锦州市',
    '210800': '辽宁省营口市',
    '210900': '辽宁省阜新市',
    '211000': '辽宁省辽阳市',
    '211100': '辽宁省盘锦市',
    '211200': '辽宁省铁岭市',
    '211300': '辽宁省朝阳市',
    '211400': '辽宁省葫芦岛市',

    '220000': '吉林省',
    '220100': '吉林省长春市',
    '220200': '吉林省吉林市',
    '220300': '吉林省四平市',
    '220400': '吉林省辽源市',
    '220500': '吉林省通化市',
    '220600': '吉林省白山市',
    '220700': '吉林省松原市',
    '220800': '吉林省白城市',

    '230000': '黑龙江省',
    '230100': '黑龙江省哈尔滨市',
    '230200': '黑龙江省齐齐哈尔市',
    '230300': '黑龙江省鸡西市',
    '230400': '黑龙江省鹤岗市',
    '230500': '黑龙江省双鸭山市',
    '230600': '黑龙江省大庆市',
    '230700': '黑龙江省伊春市',
    '230800': '黑龙江省佳木斯市',
    '230900': '黑龙江省七台河市',
    '231000': '黑龙江省牡丹江市',
    '231100': '黑龙江省黑河市',
    '231200': '黑龙江省绥化市',

    '310000': '上海市',
    '310100': '上海市',
    '310101': '上海市黄浦区',
    '310104': '上海市徐汇区',
    '310105': '上海市长宁区',
    '310106': '上海市静安区',
    '310107': '上海市普陀区',
    '310109': '上海市虹口区',
    '310110': '上海市杨浦区',
    '310112': '上海市闵行区',
    '310113': '上海市宝山区',
    '310114': '上海市嘉定区',
    '310115': '上海市浦东新区',
    '310116': '上海市金山区',
    '310117': '上海市松江区',
    '310118': '上海市青浦区',
    '310120': '上海市奉贤区',
    '310151': '上海市崇明区',

    '320000': '江苏省',
    '320100': '江苏省南京市',
    '320200': '江苏省无锡市',
    '320300': '江苏省徐州市',
    '320400': '江苏省常州市',
    '320500': '江苏省苏州市',
    '320600': '江苏省南通市',
    '320700': '江苏省连云港市',
    '320800': '江苏省淮安市',
    '320900': '江苏省盐城市',
    '321000': '江苏省扬州市',
    '321100': '江苏省镇江市',
    '321200': '江苏省泰州市',
    '321300': '江苏省宿迁市',

    '330000': '浙江省',
    '330100': '浙江省杭州市',
    '330200': '浙江省宁波市',
    '330300': '浙江省温州市',
    '330400': '浙江省嘉兴市',
    '330500': '浙江省湖州市',
    '330600': '浙江省绍兴市',
    '330700': '浙江省金华市',
    '330800': '浙江省衢州市',
    '330900': '浙江省舟山市',
    '331000': '浙江省台州市',
    '331100': '浙江省丽水市',

    '340000': '安徽省',
    '340100': '安徽省合肥市',
    '340200': '安徽省芜湖市',
    '340300': '安徽省蚌埠市',
    '340400': '安徽省淮南市',
    '340500': '安徽省马鞍山市',
    '340600': '安徽省淮北市',
    '340700': '安徽省铜陵市',
    '340800': '安徽省安庆市',
    '341000': '安徽省黄山市',
    '341100': '安徽省滁州市',
    '341200': '安徽省阜阳市',
    '341300': '安徽省宿州市',
    '341500': '安徽省六安市',
    '341600': '安徽省亳州市',
    '341700': '安徽省池州市',
    '341800': '安徽省宣城市',

    '350000': '福建省',
    '350100': '福建省福州市',
    '350200': '福建省厦门市',
    '350300': '福建省莆田市',
    '350400': '福建省三明市',
    '350500': '福建省泉州市',
    '350600': '福建省漳州市',
    '350700': '福建省南平市',
    '350800': '福建省龙岩市',
    '350900': '福建省宁德市',

    '360000': '江西省',
    '360100': '江西省南昌市',
    '360200': '江西省景德镇市',
    '360300': '江西省萍乡市',
    '360400': '江西省九江市',
    '360500': '江西省新余市',
    '360600': '江西省鹰潭市',
    '360700': '江西省赣州市',
    '360800': '江西省吉安市',
    '360900': '江西省宜春市',
    '361000': '江西省抚州市',
    '361100': '江西省上饶市',

    '370000': '山东省',
    '370100': '山东省济南市',
    '370200': '山东省青岛市',
    '370300': '山东省淄博市',
    '370400': '山东省枣庄市',
    '370500': '山东省东营市',
    '370600': '山东省烟台市',
    '370700': '山东省潍坊市',
    '370800': '山东省济宁市',
    '370900': '山东省泰安市',
    '371000': '山东省威海市',
    '371100': '山东省日照市',
    '371200': '山东省莱芜市',
    '371300': '山东省临沂市',
    '371400': '山东省德州市',
    '371500': '山东省聊城市',
    '371600': '山东省滨州市',
    '371700': '山东省菏泽市',

    '410000': '河南省',
    '410100': '河南省郑州市',
    '410200': '河南省开封市',
    '410300': '河南省洛阳市',
    '410400': '河南省平顶山市',
    '410500': '河南省安阳市',
    '410600': '河南省鹤壁市',
    '410700': '河南省新乡市',
    '410800': '河南省焦作市',
    '410900': '河南省濮阳市',
    '411000': '河南省许昌市',
    '411100': '河南省漯河市',
    '411200': '河南省三门峡市',
    '411300': '河南省南阳市',
    '411400': '河南省商丘市',
    '411500': '河南省信阳市',
    '411600': '河南省周口市',
    '411700': '河南省驻马店市',

    '420000': '湖北省',
    '420100': '湖北省武汉市',
    '420200': '湖北省黄石市',
    '420300': '湖北省十堰市',
    '420500': '湖北省宜昌市',
    '420600': '湖北省襄阳市',
    '420700': '湖北省鄂州市',
    '420800': '湖北省荆门市',
    '420900': '湖北省孝感市',
    '421000': '湖北省荆州市',
    '421100': '湖北省黄冈市',
    '421200': '湖北省咸宁市',
    '421300': '湖北省随州市',

    '430000': '湖南省',
    '430100': '湖南省长沙市',
    '430200': '湖南省株洲市',
    '430300': '湖南省湘潭市',
    '430400': '湖南省衡阳市',
    '430500': '湖南省邵阳市',
    '430600': '湖南省岳阳市',
    '430700': '湖南省常德市',
    '430800': '湖南省张家界市',
    '430900': '湖南省益阳市',
    '431000': '湖南省郴州市',
    '431100': '湖南省永州市',
    '431200': '湖南省怀化市',
    '431300': '湖南省娄底市',

    '440000': '广东省',
    '440100': '广东省广州市',
    '440200': '广东省韶关市',
    '440300': '广东省深圳市',
    '440400': '广东省珠海市',
    '440500': '广东省汕头市',
    '440600': '广东省佛山市',
    '440700': '广东省江门市',
    '440800': '广东省湛江市',
    '440900': '广东省茂名市',
    '441200': '广东省肇庆市',
    '441300': '广东省惠州市',
    '441400': '广东省梅州市',
    '441500': '广东省汕尾市',
    '441600': '广东省河源市',
    '441700': '广东省阳江市',
    '441800': '广东省清远市',
    '441900': '广东省东莞市',
    '442000': '广东省中山市',
    '445100': '广东省潮州市',
    '445200': '广东省揭阳市',
    '445300': '广东省云浮市',

    '450000': '广西壮族自治区',
    '450100': '广西南宁市',
    '450200': '广西柳州市',
    '450300': '广西桂林市',
    '450400': '广西梧州市',
    '450500': '广西北海市',
    '450600': '广西防城港市',
    '450700': '广西钦州市',
    '450800': '广西贵港市',
    '450900': '广西玉林市',
    '451000': '广西百色市',
    '451100': '广西贺州市',
    '451200': '广西河池市',
    '451300': '广西来宾市',
    '451400': '广西崇左市',

    '460000': '海南省',
    '460100': '海南省海口市',
    '460200': '海南省三亚市',
    '460300': '海南省三沙市',
    '460400': '海南省儋州市',

    '500000': '重庆市',
    '500100': '重庆市',
    '500101': '重庆市万州区',
    '500102': '重庆市涪陵区',
    '500103': '重庆市渝中区',
    '500104': '重庆市大渡口区',
    '500105': '重庆市江北区',
    '500106': '重庆市沙坪坝区',
    '500107': '重庆市九龙坡区',
    '500108': '重庆市南岸区',
    '500109': '重庆市北碚区',
    '500110': '重庆市綦江区',
    '500111': '重庆市大足区',
    '500112': '重庆市渝北区',
    '500113': '重庆市巴南区',
    '500114': '重庆市黔江区',
    '500115': '重庆市长寿区',
    '500116': '重庆市江津区',
    '500117': '重庆市合川区',
    '500118': '重庆市永川区',
    '500119': '重庆市南川区',
    '500120': '重庆市璧山区',
    '500151': '重庆市铜梁区',
    '500152': '重庆市潼南区',
    '500153': '重庆市荣昌区',
    '500154': '重庆市开州区',
    '500155': '重庆市梁平区',
    '500156': '重庆市武隆区',

    '510000': '四川省',
    '510100': '四川省成都市',
    '510300': '四川省自贡市',
    '510400': '四川省攀枝花市',
    '510500': '四川省泸州市',
    '510600': '四川省德阳市',
    '510700': '四川省绵阳市',
    '510800': '四川省广元市',
    '510900': '四川省遂宁市',
    '511000': '四川省内江市',
    '511100': '四川省乐山市',
    '511300': '四川省南充市',
    '511400': '四川省眉山市',
    '511500': '四川省宜宾市',
    '511600': '四川省广安市',
    '511700': '四川省达州市',
    '511800': '四川省雅安市',
    '511900': '四川省巴中市',
    '512000': '四川省资阳市',

    '520000': '贵州省',
    '520100': '贵州省贵阳市',
    '520200': '贵州省六盘水市',
    '520300': '贵州省遵义市',
    '520400': '贵州省安顺市',
    '520500': '贵州省毕节市',
    '520600': '贵州省铜仁市',

    '530000': '云南省',
    '530100': '云南省昆明市',
    '530300': '云南省曲靖市',
    '530400': '云南省玉溪市',
    '530500': '云南省保山市',
    '530600': '云南省昭通市',
    '530700': '云南省丽江市',
    '530800': '云南省普洱市',
    '530900': '云南省临沧市',

    '540000': '西藏自治区',
    '540100': '西藏拉萨市',
    '540200': '西藏日喀则市',
    '540300': '西藏昌都市',
    '540400': '西藏林芝市',
    '540500': '西藏山南市',
    '540600': '西藏那曲市',
    '540700': '西藏阿里地区',

    '610000': '陕西省',
    '610100': '陕西省西安市',
    '610200': '陕西省铜川市',
    '610300': '陕西省宝鸡市',
    '610400': '陕西省咸阳市',
    '610500': '陕西省渭南市',
    '610600': '陕西省延安市',
    '610700': '陕西省汉中市',
    '610800': '陕西省榆林市',
    '610900': '陕西省安康市',
    '611000': '陕西省商洛市',

    '620000': '甘肃省',
    '620100': '甘肃省兰州市',
    '620200': '甘肃省嘉峪关市',
    '620300': '甘肃省金昌市',
    '620400': '甘肃省白银市',
    '620500': '甘肃省天水市',
    '620600': '甘肃省武威市',
    '620700': '甘肃省张掖市',
    '620800': '甘肃省平凉市',
    '620900': '甘肃省酒泉市',
    '621000': '甘肃省庆阳市',
    '621100': '甘肃省定西市',
    '621200': '甘肃省陇南市',

    '630000': '青海省',
    '630100': '青海省西宁市',
    '630200': '青海省海东市',

    '640000': '宁夏回族自治区',
    '640100': '宁夏银川市',
    '640200': '宁夏石嘴山市',
    '640300': '宁夏吴忠市',
    '640400': '宁夏固原市',
    '640500': '宁夏中卫市',

    '650000': '新疆维吾尔自治区',
    '650100': '新疆乌鲁木齐市',
    '650200': '新疆克拉玛依市',
    '650400': '新疆吐鲁番市',
    '650500': '新疆哈密市',

    '710000': '台湾省',
    '810000': '香港特别行政区',
    '820000': '澳门特别行政区'
  }

  const regionCode = idCard.substring(0, 6)

  // 精确匹配
  if (regionMap[regionCode]) {
    return regionMap[regionCode]
  }

  // 模糊匹配（省级）
  const provinceCode = regionCode.substring(0, 2) + '0000'
  if (regionMap[provinceCode]) {
    return regionMap[provinceCode]
  }

  // 模糊匹配（市级）
  const cityCode = regionCode.substring(0, 4) + '00'
  if (regionMap[cityCode]) {
    return regionMap[cityCode]
  }

  return '未知地区'
}

const Students = () => {
  const dispatch = useDispatch()
  const { students, classes } = useSelector(state => state.data)

  // 使用全局学年Context
  const { currentYear, systemYear, setTemporaryYear, isUsingTempYear } = useAcademicYear()

  // 智能导入相关状态
  const [smartImportVisible, setSmartImportVisible] = useState(false)
  const [importStep, setImportStep] = useState(0) // 0: 选择模式, 1: 字段映射, 2: 结果
  const [importMode, setImportMode] = useState('incremental')
  const [autoCreateClasses, setAutoCreateClasses] = useState(true)
  const [fileData, setFileData] = useState(null)
  const [excelHeaders, setExcelHeaders] = useState([])
  const [mappingConfig, setMappingConfig] = useState({})
  const [previewData, setPreviewData] = useState([])
  const [importing, setImporting] = useState(false)
  const [importProgress, setImportProgress] = useState(0)
  const [importResults, setImportResults] = useState(null)

  // 系统字段定义 - 按照新的字段结构
  const systemFields = [
    { key: 'real_name', title: '姓名', required: true },
    { key: 'gender', title: '性别', required: false },
    { key: 'birth_date', title: '出生日期', required: false },
    { key: 'grade_code', title: '年级编号', required: false },
    { key: 'class_code', title: '班级编号', required: false },
    { key: 'class_name', title: '班级名称', required: false },
    { key: 'student_no', title: '学籍号', required: false },
    { key: 'education_id', title: '教育ID', required: false },
    { key: 'ethnicity', title: '民族', required: false },
    { key: 'home_address', title: '家庭住址', required: false },
    { key: 'origin', title: '学生来源', required: false },
    { key: 'id_card', title: '身份证号', required: false }
  ]

  // 导入模式选项 - 重新设计，逻辑更清晰
  const importModeOptions = [
    {
      value: 'incremental',
      label: '增量导入',
      description: '只添加新学生，已存在的学生跳过不处理（根据索引字段判断）'
    },
    {
      value: 'fill_only',
      label: '填充数据',
      description: '只为已存在的学生填充空字段，不创建新学生，不覆盖已有数据'
    },
    {
      value: 'replace',
      label: '覆盖导入',
      description: '⚠️ 清空所有现有学生，然后导入新数据（全量替换，谨慎操作）'
    }
  ]

  // 索引字段选项 - 用于匹配学生
  const indexFieldOptions = [
    { value: 'student_no', label: '学籍号', description: '全国学籍号（格式：G+身份证号）' },
    { value: 'education_id', label: '教育ID', description: '教育系统分配的唯一ID' }
  ]
  const [indexField, setIndexField] = useState('student_no')
  const [isModalVisible, setIsModalVisible] = useState(false)
  const [modalType, setModalType] = useState('create') // 'create' | 'edit'
  const [editingStudentId, setEditingStudentId] = useState(null) // 添加编辑中的学生ID状态
  const [searchText, setSearchText] = useState('')
  const [filterGrade, setFilterGrade] = useState('')
  const [filterClass, setFilterClass] = useState('')
  const [filterGender, setFilterGender] = useState('')
  const [form] = Form.useForm()

  // 统计数据状态
  const [statistics, setStatistics] = useState({
    total: 0,
    gradeStats: {},
    classStats: {},
    genderStats: { male: 0, female: 0 },
    ethnicityStats: {},
    statusStats: { active: 0, inactive: 0 }
  })

  // 获取统计数据
  const fetchStatistics = async () => {
    try {
      const response = await academicService.students.getStatistics()
      if (response.success) {
        setStatistics(response.data)
      }
    } catch (error) {
      console.error('获取统计数据失败:', error)
    }
  }

  console.log('Students - students:', students)
  console.log('Students - classes:', classes)

  // 获取学生列表
  const loadStudents = (params = {}) => {
    const searchParams = {
      page: students.page || 1,
      page_size: students.pageSize || 20,
      // 默认使用当前选择的学年，除非明确指定了 academic_year
      academic_year: currentYear,
      ...params
    }

    // 如果没有明确指定status，则不设置status参数，让后端返回所有状态的学生
    // 这样可以显示包括离校学生在内的所有学生
    if (!searchParams.status) {
      // 不设置status参数，后端会返回所有状态的学生
      // 注意：这里我们需要修改后端逻辑，让它在没有status参数时返回所有学生
    }

    if (searchText) {
      searchParams.search = searchText
    }
    if (filterGrade) {
      searchParams.grade = filterGrade
    }
    if (filterClass) {
      searchParams.class_id = filterClass
    }
    if (filterGender) {
      searchParams.gender = filterGender
    }

    console.log('获取学生列表，参数:', searchParams)
    dispatch(fetchStudents(searchParams))
  }

  // 初始加载 和 学年变化时重新加载
  useEffect(() => {
    loadStudents({ page: 1 })
    fetchStatistics() // 获取统计数据
    // 获取班级列表用于筛选
    dispatch(fetchClasses({ page: 1, page_size: 100 }))
  }, [currentYear]) // 当学年变化时重新加载


  // 错误处理
  useEffect(() => {
    if (students.error) {
      message.error(`操作失败: ${students.error}`)
      dispatch(clearStudentsError())
    }
  }, [students.error, dispatch])

  // 智能导入核心功能
  // 从学籍号提取身份证信息
  const extractIdCardInfo = (studentNo) => {
    if (!studentNo || !studentNo.startsWith('G') || studentNo.length !== 19) {
      return null
    }

    const idCard = studentNo.substring(1)
    if (idCard.length !== 18) return null

    try {
      const birthYear = idCard.substring(6, 10)
      const birthMonth = idCard.substring(10, 12)
      const birthDay = idCard.substring(12, 14)
      const birthDate = `${birthYear}-${birthMonth}-${birthDay}`

      const genderCode = parseInt(idCard.substring(16, 17))
      const gender = genderCode % 2 === 1 ? 'male' : 'female'

      const regionCode = idCard.substring(0, 6)
      const regionMap = {
        '110000': '北京市', '120000': '天津市', '130000': '河北省', '140000': '山西省',
        '150000': '内蒙古', '210000': '辽宁省', '220000': '吉林省', '230000': '黑龙江省',
        '310000': '上海市', '320000': '江苏省', '330000': '浙江省', '340000': '安徽省',
        '350000': '福建省', '360000': '江西省', '370000': '山东省', '410000': '河南省',
        '420000': '湖北省', '430000': '湖南省', '440000': '广东省', '450000': '广西',
        '460000': '海南省', '500000': '重庆市', '510000': '四川省', '520000': '贵州省',
        '530000': '云南省', '540000': '西藏', '610000': '陕西省', '620000': '甘肃省',
        '630000': '青海省', '640000': '宁夏', '650000': '新疆'
      }

      const provinceCode = regionCode.substring(0, 2) + '0000'
      const origin = regionMap[provinceCode] || '未知地区'

      return { birth_date: birthDate, gender: gender, origin: origin, id_card: idCard }
    } catch (error) {
      return null
    }
  }

  // 智能字段映射
  const smartFieldMapping = (headers) => {
    const mapping = {}
    systemFields.forEach(field => {
      const matchedHeader = headers.find(header => {
        const headerLower = header.toLowerCase()
        const titleLower = field.title.toLowerCase()

        if (header === field.title) return true
        if (headerLower.includes(titleLower) || titleLower.includes(headerLower)) return true

        const specialMatches = {
          '姓名': ['name', '学生姓名', '真实姓名'],
          '性别': ['gender', 'sex'],
          '出生日期': ['birthday', 'birth', '生日'],
          '年级': ['grade', '年级'],
          '班级': ['class', 'className', '班级名称'],
          '学籍号': ['student_no', 'studentno', '学号'],
          '教育ID': ['education_id', 'educationid'],
          '民族': ['ethnicity', 'nation'],
          '家庭住址': ['address', 'home_address', '住址'],
          '学生来源': ['origin', 'province', '籍贯'],
          '身份证号': ['id_card', 'idcard', '身份证']
        }

        const matches = specialMatches[field.title] || []
        return matches.some(match => headerLower.includes(match) || match.includes(headerLower))
      })

      mapping[field.key] = matchedHeader || ''
    })
    return mapping
  }

  // 处理Excel文件上传
  const handleSmartFileUpload = (file) => {
    const isExcel = file.type === 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' ||
      file.type === 'application/vnd.ms-excel'
    if (!isExcel) {
      message.error('请上传Excel文件')
      return false
    }

    const reader = new FileReader()
    reader.onload = async (e) => {
      try {
        const data = new Uint8Array(e.target.result)
        // 动态导入XLSX
        const XLSX = await import('xlsx')
        const workbook = XLSX.read(data, { type: 'array' })
        const firstSheetName = workbook.SheetNames[0]
        const worksheet = workbook.Sheets[firstSheetName]
        const jsonData = XLSX.utils.sheet_to_json(worksheet)

        if (jsonData.length === 0) {
          message.error('Excel文件中没有数据')
          return
        }

        const headers = Object.keys(jsonData[0])
        setExcelHeaders(headers)
        setFileData(jsonData)
        setPreviewData(jsonData.slice(0, 5))
        setMappingConfig(smartFieldMapping(headers))
        setImportStep(1)
        message.success('文件解析成功，请配置字段映射')
      } catch (error) {
        message.error('文件解析失败：' + error.message)
      }
    }
    reader.readAsArrayBuffer(file)
    return false
  }

  // 执行智能导入
  const handleSmartImport = async () => {
    if (!fileData || importStep !== 1) {
      message.error('请先选择文件并配置映射')
      return
    }

    const requiredFields = systemFields.filter(field => field.required)
    const missingFields = requiredFields.filter(field => !mappingConfig[field.key])

    if (missingFields.length > 0) {
      message.error(`请配置必填字段：${missingFields.map(f => f.title).join('、')}`)
      return
    }

    setImporting(true)
    setImportProgress(0)

    try {
      const mappedData = fileData.map((item) => {
        const mappedItem = {}

        systemFields.forEach(field => {
          const excelHeader = mappingConfig[field.key]
          if (excelHeader && item[excelHeader] !== undefined && item[excelHeader] !== null) {
            let value = item[excelHeader]

            // 确保所有字符串字段都转换为字符串
            if (field.key === 'gender') {
              if (typeof value === 'number') {
                value = value === 1 ? 'male' : 'female'
              } else {
                value = typeof value === 'string' && value.trim() === '男' ? 'male' : 'female'
              }
            } else if (field.key === 'birth_date') {
              if (value instanceof Date) {
                value = value.toISOString().split('T')[0]
              } else if (typeof value === 'string') {
                value = value.trim()
              } else {
                value = String(value)
              }
            } else if (field.key === 'ethnicity') {
              // 民族字段特殊处理
              value = String(value).trim()
              const ethnicityMap = {
                '1': '汉族', '01': '汉族',
                '2': '蒙古族', '02': '蒙古族',
                '3': '回族', '03': '回族',
                '4': '藏族', '04': '藏族',
                '5': '维吾尔族', '05': '维吾尔族'
              }
              if (ethnicityMap[value]) {
                value = ethnicityMap[value]
              } else if (value === '' || value === 'undefined') {
                value = '汉族'
              }
            } else {
              // 其他字段确保为字符串类型
              value = String(value).trim()
            }

            mappedItem[field.key] = value
          }
        })

        // 从学籍号自动提取信息
        if (mappedItem.student_no) {
          const extractedInfo = extractIdCardInfo(mappedItem.student_no)
          if (extractedInfo) {
            if (!mappedItem.birth_date && extractedInfo.birth_date) {
              mappedItem.birth_date = extractedInfo.birth_date
            }
            if (!mappedItem.gender && extractedInfo.gender) {
              mappedItem.gender = extractedInfo.gender
            }
            if (!mappedItem.origin && extractedInfo.origin) {
              mappedItem.origin = extractedInfo.origin
            }
            if (!mappedItem.id_card && extractedInfo.id_card) {
              mappedItem.id_card = extractedInfo.id_card
            }
          }
        }

        return mappedItem
      })

      // 调用批量导入API - 创建异步任务
      const createResult = await academicService.students.batchImport({
        students: mappedData,
        mode: importMode,
        index_field: indexField,
        auto_create_classes: autoCreateClasses
      })

      console.log('📋 任务创建结果:', createResult)

      if (!createResult.task_id) {
        // 没有task_id，可能是直接返回结果（旧版API）
        setImportProgress(100)
        setImportResults({
          total: createResult.total || mappedData.length,
          created: createResult.success || 0,
          updated: createResult.updated || 0,
          skipped: createResult.skipped || 0,
          errors: createResult.errors || [],
          created_classes: createResult.created_classes || 0,
          relations_created: createResult.relations_created || 0
        })
        setImporting(false)
        setImportStep(2)
        loadStudents()
        message.success(createResult.message || '导入成功')
        return
      }

      // 有task_id，开始轮询进度
      const taskId = createResult.task_id
      const totalRecords = createResult.total || mappedData.length

      message.info(`开始处理 ${totalRecords} 条数据...`)

      // 轮询任务状态
      let pollCount = 0
      const maxPolls = 300 // 最多轮询5分钟

      const pollStatus = async () => {
        pollCount++

        try {
          const statusResult = await academicService.students.getImportStatus(taskId)

          if (!statusResult.data) {
            if (pollCount < maxPolls) {
              setTimeout(pollStatus, 500)
            }
            return
          }

          const taskData = statusResult.data
          const taskProgress = taskData.progress

          // 更新进度条
          if (taskProgress) {
            const percent = Math.round(taskProgress.percentage || 0)
            setImportProgress(percent)
          }

          // 检查任务状态
          if (taskData.status === 'completed') {
            setImportProgress(100)

            const result = taskData.result || {}
            console.log('📦 任务完成，结果:', result)

            // 设置导入结果 - 确保所有字段都有默认值
            setImportResults({
              total: result.total || totalRecords,
              created: result.success || result.created || 0,
              updated: result.updated || 0,
              skipped: result.skipped || 0,
              errors: result.errors || [],
              created_classes: result.created_classes || 0,
              relations_created: result.relations_created || 0
            })

            setImporting(false)
            setImportStep(2)
            loadStudents()
            message.success(result.message || `导入完成！创建 ${result.success || 0} 个学生`)
            return
          }

          if (taskData.status === 'failed') {
            setImporting(false)
            setImportProgress(0)
            message.error(taskData.error || '导入失败')
            return
          }

          // 继续轮询
          if (pollCount < maxPolls) {
            const interval = taskProgress && taskProgress.percentage > 90 ? 300 : 500
            setTimeout(pollStatus, interval)
          } else {
            setImporting(false)
            message.warning('导入超时，请检查后台任务状态')
          }

        } catch (error) {
          console.error('轮询失败:', error)
          if (pollCount < maxPolls) {
            setTimeout(pollStatus, 1000)
          }
        }
      }

      // 立即开始第一次轮询
      pollStatus()
    } catch (error) {
      setImporting(false)
      setImportProgress(0)
      message.error(error.response?.data?.detail || error.message || '导入失败')
    }
  }

  // 重置智能导入
  const resetSmartImport = () => {
    setImportStep(0)
    setFileData(null)
    setExcelHeaders([])
    setMappingConfig({})
    setPreviewData([])
    setImportResults(null)
    setImportProgress(0)
    setAutoCreateClasses(true)
    setIndexField('student_no')
  }

  // 表格列定义 - 按照新的字段结构
  const columns = [
    {
      title: (
        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
          <div>年级编号</div>
          <div style={{ fontSize: '11px', color: '#999', fontWeight: 'normal', whiteSpace: 'nowrap' }}>
            共{Object.keys(statistics.gradeStats).length}个年级
          </div>
        </div>
      ),
      dataIndex: 'grade_code',
      key: 'grade_code',
      width: 120,
      fixed: 'left',
      align: 'center',
      render: (gradeCode) => {
        if (!gradeCode) return <Tag color="default">未分配</Tag>
        return <span style={{ fontFamily: 'monospace', fontWeight: 'bold' }}>{gradeCode}</span>
      },
      filters: Object.entries(statistics.gradeStats)
        .sort(([a], [b]) => a.localeCompare(b)) // 按年级代码排序
        .map(([grade, gradeInfo]) => ({
          text: `${grade} (${getGradeName(grade)}) - ${gradeInfo.count || gradeInfo}人`,
          value: grade
        })),
      onFilter: (value, record) => {
        const recordValue = String(record.grade_code || '')  // 强制转换为字符串
        if (Array.isArray(value)) {
          return value.includes(recordValue)
        }
        return recordValue === String(value)
      },
      filterMultiple: true
    },
    {
      title: (
        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
          <div>班级编号</div>
          <div style={{ fontSize: '11px', color: '#999', fontWeight: 'normal', whiteSpace: 'nowrap' }}>
            共{Object.keys(statistics.classStats).length}个班级
          </div>
        </div>
      ),
      dataIndex: 'class_code',
      key: 'class_code',
      width: 140,
      fixed: 'left',
      align: 'center',
      render: (classCode) => {
        if (!classCode) return <Tag color="default">未分配</Tag>
        return <span style={{ fontFamily: 'monospace', color: '#1890ff', fontWeight: 'bold' }}>{classCode}</span>
      },
      filters: classes.items.map(cls => ({
        text: `${cls.class_code} (${cls.class_name}) - ${statistics.classStats[cls.class_code]?.count || 0}人`,
        value: cls.class_code
      })),
      onFilter: (value, record) => {
        const recordValue = String(record.class_code || '')  // 强制转换为字符串
        if (Array.isArray(value)) {
          return value.includes(recordValue)
        }
        return recordValue === String(value)
      },
      filterMultiple: true
    },
    {
      title: '班级名称',
      dataIndex: 'class_name',
      key: 'class_name',
      width: 120,
      fixed: 'left',
      align: 'center',
      render: (className) => {
        if (!className) return <Tag color="default">未分配</Tag>
        return <span style={{ color: '#1890ff', fontWeight: 500 }}>{className}</span>
      }
    },
    {
      title: '姓名',
      dataIndex: 'real_name', // 使用正确的字段名
      key: 'real_name',
      width: 100,
      fixed: 'left',
      align: 'center',
      render: (text) => (
        <span style={{ fontWeight: 500 }}>{text || '未设置'}</span>
      )
    },
    {
      title: '学籍号',
      dataIndex: 'student_no', // 修正字段映射 - 学籍号应该显示student_no字段
      key: 'student_no',
      width: 180,
      align: 'center',
      render: (text) => (
        <span
          style={{
            fontFamily: 'monospace',
            fontSize: '12px',
            whiteSpace: 'nowrap'
          }}
        >
          {text || '未设置'}
        </span>
      )
    },
    {
      title: '教育ID',
      dataIndex: 'education_id', // 修正字段映射 - 教育ID应该显示education_id字段
      key: 'education_id',
      width: 120,
      align: 'center',
      render: (text) => (
        <span style={{
          fontFamily: 'monospace',
          color: text ? '#666' : '#ccc',
          fontSize: '12px'
        }}>
          {text || '未设置'}
        </span>
      )
    },
    {
      title: (
        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
          <div>民族</div>
          <div style={{ fontSize: '11px', color: '#999', fontWeight: 'normal', whiteSpace: 'nowrap' }}>
            共{Object.keys(statistics.ethnicityStats).length}个民族
          </div>
        </div>
      ),
      dataIndex: 'ethnicity',
      key: 'ethnicity',
      width: 100,
      align: 'center',
      render: (text) => {
        // 前端兜底转换民族代码为中文
        const convertEthnicity = (code) => {
          if (!code || code === 'null' || code === 'none') return '汉族'

          // 如果已经是中文，直接返回
          if (/[\u4e00-\u9fff]/.test(code)) return code

          // 完整的民族代码映射表（与后端保持一致）
          const ethnicityMap = {
            '01': '汉族', '1': '汉族',
            '02': '蒙古族', '2': '蒙古族',
            '03': '回族', '3': '回族',
            '04': '藏族', '4': '藏族',
            '05': '维吾尔族', '5': '维吾尔族',
            '06': '苗族', '6': '苗族',
            '07': '彝族', '7': '彝族',
            '08': '壮族', '8': '壮族',
            '09': '布依族', '9': '布依族',
            '10': '朝鲜族',
            '11': '满族',
            '12': '侗族',
            '13': '瑶族',
            '14': '白族',
            '15': '土家族',
            '16': '哈尼族',
            '17': '哈萨克族',
            '18': '傣族',
            '19': '黎族',
            '20': '傈僳族',
            '21': '佤族',
            '22': '畲族',
            '23': '高山族',
            '24': '拉祜族',
            '25': '水族',
            '26': '东乡族',
            '27': '纳西族',
            '28': '景颇族',
            '29': '柯尔克孜族',
            '30': '土族',
            '31': '达斡尔族',
            '32': '仫佬族',
            '33': '羌族',
            '34': '布朗族',
            '35': '撒拉族',
            '36': '毛南族',
            '37': '仡佬族',
            '38': '锡伯族',
            '39': '阿昌族',
            '40': '普米族',
            '41': '塔吉克族',
            '42': '怒族',
            '43': '乌孜别克族',
            '44': '俄罗斯族',
            '45': '鄂温克族',
            '46': '德昂族',
            '47': '保安族',
            '48': '裕固族',
            '49': '京族',
            '50': '塔塔尔族',
            '51': '独龙族',
            '52': '鄂伦春族',
            '53': '赫哲族',
            '54': '门巴族',
            '55': '珞巴族',
            '56': '基诺族',
            'han': '汉族', 'mongol': '蒙古族', 'hui': '回族', 'unknown': '汉族'
          }

          return ethnicityMap[String(code).toLowerCase()] || '汉族'
        }

        return <span>{convertEthnicity(text)}</span>
      },
      filters: Object.entries(statistics.ethnicityStats)
        .sort(([, a], [, b]) => b - a) // 按人数排序
        .slice(0, 10) // 只显示前10个民族
        .map(([ethnicity, count]) => ({
          text: `${ethnicity} (${count}人)`,
          value: ethnicity
        })),
      onFilter: (value, record) => {
        const convertEthnicity = (code) => {
          if (!code || code === 'null' || code === 'none') return '汉族'
          if (/[\u4e00-\u9fff]/.test(code)) return code
          const ethnicityMap = {
            '01': '汉族', '1': '汉族',
            '02': '蒙古族', '2': '蒙古族',
            '03': '回族', '3': '回族',
            '04': '藏族', '4': '藏族',
            '05': '维吾尔族', '5': '维吾尔族',
            '06': '苗族', '6': '苗族',
            '07': '彝族', '7': '彝族',
            '08': '壮族', '8': '壮族',
            '09': '布依族', '9': '布依族',
            '10': '朝鲜族',
            '11': '满族',
            '12': '侗族',
            '13': '瑶族',
            '14': '白族',
            '15': '土家族',
            '16': '哈尼族',
            '17': '哈萨克族',
            '18': '傣族',
            '19': '黎族',
            '20': '傈僳族',
            '21': '佤族',
            '22': '畲族',
            '23': '高山族',
            '24': '拉祜族',
            '25': '水族',
            '26': '东乡族',
            '27': '纳西族',
            '28': '景颇族',
            '29': '柯尔克孜族',
            '30': '土族',
            '31': '达斡尔族',
            '32': '仫佬族',
            '33': '羌族',
            '34': '布朗族',
            '35': '撒拉族',
            '36': '毛南族',
            '37': '仡佬族',
            '38': '锡伯族',
            '39': '阿昌族',
            '40': '普米族',
            '41': '塔吉克族',
            '42': '怒族',
            '43': '乌孜别克族',
            '44': '俄罗斯族',
            '45': '鄂温克族',
            '46': '德昂族',
            '47': '保安族',
            '48': '裕固族',
            '49': '京族',
            '50': '塔塔尔族',
            '51': '独龙族',
            '52': '鄂伦春族',
            '53': '赫哲族',
            '54': '门巴族',
            '55': '珞巴族',
            '56': '基诺族',
            'han': '汉族', 'mongol': '蒙古族', 'hui': '回族', 'unknown': '汉族'
          }
          return ethnicityMap[String(code).toLowerCase()] || '汉族'
        }

        const ethnicity = convertEthnicity(record.ethnicity)
        if (Array.isArray(value)) {
          return value.includes(ethnicity)
        }
        return ethnicity === value
      },
      filterMultiple: true
    },
    {
      title: (
        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
          <div>性别</div>
          <div style={{ fontSize: '11px', color: '#999', fontWeight: 'normal', whiteSpace: 'nowrap' }}>
            男:{statistics.genderStats?.male || 0} | 女:{statistics.genderStats?.female || 0}
          </div>
        </div>
      ),
      dataIndex: 'gender',
      key: 'gender',
      width: 100,
      align: 'center',
      render: (gender) => (
        <Tag className="status-tag" color={gender === 'male' ? 'blue' : 'pink'}>
          {gender === 'male' ? '男' : '女'}
        </Tag>
      ),
      filters: [
        { text: `男 (${statistics.genderStats?.male || 0}人)`, value: 'male' },
        { text: `女 (${statistics.genderStats?.female || 0}人)`, value: 'female' }
      ],
      onFilter: (value, record) => {
        if (Array.isArray(value)) {
          return value.includes(record.gender)
        }
        return record.gender === value
      },
      filterMultiple: true
    },
    {
      title: '出生日期',
      dataIndex: 'birth_date',
      key: 'birth_date',
      width: 120,
      align: 'center',
      render: (date) => date ? new Date(date).toLocaleDateString('zh-CN') : '-'
    },
    {
      title: '年龄',
      dataIndex: 'age',
      key: 'age',
      width: 80,
      align: 'center',
      render: (age, record) => {
        // 如果没有年龄，根据出生日期计算
        if (age) return `${age}岁`
        if (record.birth_date) {
          const birthYear = new Date(record.birth_date).getFullYear()
          const currentYear = new Date().getFullYear()
          const calculatedAge = currentYear - birthYear
          return `${calculatedAge}岁`
        }
        return '-'
      }
    },
    {
      title: '家庭住址',
      dataIndex: 'home_address',
      key: 'home_address',
      width: 200,
      align: 'center',
      ellipsis: true,
      render: (text) => <span title={text}>{text || '未填写'}</span>
    },
    {
      title: '身份证号',
      dataIndex: 'id_card',
      key: 'id_card',
      width: 180,
      align: 'center',
      render: (text) => (
        <span
          style={{
            fontFamily: 'monospace',
            fontSize: '12px',
            whiteSpace: 'nowrap'
          }}
        >
          {text ? `${text.substring(0, 6)}****${text.substring(text.length - 4)}` : '未填写'}
        </span>
      )
    },
    {
      title: '学生来源',
      dataIndex: 'origin',
      key: 'origin',
      width: 120,
      align: 'center',
      render: (text, record) => {
        // 如果已有学生来源，直接显示
        if (text && text !== '未知') return <span>{text}</span>

        // 尝试从身份证号提取籍贯
        if (record.id_card) {
          const origin = extractOriginFromIdCard(record.id_card)
          return <span style={{ color: '#1890ff' }}>{origin}</span>
        }

        // 尝试从学籍号提取籍贯（学籍号格式：G+身份证号）
        if (record.student_no && record.student_no.startsWith('G') && record.student_no.length === 19) {
          const idCard = record.student_no.substring(1) // 去掉开头的G
          const origin = extractOriginFromIdCard(idCard)
          return <span style={{ color: '#1890ff' }}>{origin}</span>
        }

        return <span style={{ color: '#ccc' }}>未知</span>
      }
    },
    {
      title: (
        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
          <div>状态</div>
          <div style={{ fontSize: '11px', color: '#999', fontWeight: 'normal', whiteSpace: 'nowrap' }}>
            在学:{statistics.statusStats?.active || 0} | 离校:{statistics.statusStats?.inactive || 0}
          </div>
        </div>
      ),
      dataIndex: 'status',
      key: 'status',
      width: 120,
      align: 'center',
      render: (status) => (
        <Tag className="status-tag" color={status === 'active' ? 'success' : 'default'}>
          {status === 'active' ? '在学' : '离校'}
        </Tag>
      ),
      filters: [
        { text: `在学 (${statistics.statusStats?.active || 0}人)`, value: 'active' },
        { text: `离校 (${statistics.statusStats?.inactive || 0}人)`, value: 'inactive' }
      ],
      onFilter: (value, record) => {
        if (Array.isArray(value)) {
          return value.includes(record.status)
        }
        return record.status === value
      },
      filterMultiple: true
    },
    {
      title: '操作',
      key: 'actions',
      width: 150,
      fixed: 'right',
      align: 'center',
      render: (_, record) => (
        <Space size="middle">
          <Button type="link" icon={<EditOutlined />} onClick={() => handleEdit(record)}>
            编辑
          </Button>
          <Button type="link" danger icon={<DeleteOutlined />} onClick={() => handleDelete(record.id)}>
            删除
          </Button>
        </Space>
      )
    }
  ]

  // 处理创建学生
  const handleCreate = () => {
    setModalType('create')
    setIsModalVisible(true)
    form.resetFields()
  }

  // 处理编辑学生
  const handleEdit = (record) => {
    setModalType('edit')
    setIsModalVisible(true)
    setEditingStudentId(record.id) // 设置编辑中的学生ID
    dispatch(setSelectedStudent(record))

    // 设置表单值 - 只映射Student模型中实际存在的字段
    const formValues = {
      real_name: record.real_name || '',
      gender: record.gender || 'male',
      birth_date: record.birth_date ? dayjs(record.birth_date) : null,
      ethnicity: record.ethnicity || '汉族',
      id_card: record.id_card || '',
      student_no: record.student_no || '',
      education_id: record.education_id || '',
      home_address: record.home_address || '',
      status: record.status || 'active'
      // 移除了非Student模型字段的映射：grade_code, class_code, class_name, origin
      // 这些字段在表格中显示，但不应该在编辑表单中设置，因为它们是派生字段
    }
    form.setFieldsValue(formValues)
  }

  // 处理删除学生
  const handleDelete = async (studentId) => {
    try {
      await dispatch(deleteStudent(studentId)).unwrap()
      message.success('学生删除成功')
      loadStudents() // 刷新列表
      fetchStatistics() // 刷新统计数据
    } catch (error) {
      message.error(`删除失败: ${error}`)
    }
  }

  // 清空所有学生
  const handleDeleteAll = () => {
    Modal.confirm({
      title: '⚠️ 危险操作确认',
      content: (
        <div>
          <p style={{ color: '#ff4d4f', fontWeight: 'bold' }}>
            您确定要清空所有学生信息吗？
          </p>
          <p>此操作将隐藏系统中的所有学生数据，包括：</p>
          <ul style={{ marginLeft: 20, color: '#666' }}>
            <li>所有学生的基本信息</li>
            <li>学生的班级关联关系</li>
            <li>相关的体测成绩数据</li>
          </ul>
          <p style={{ color: '#1890ff' }}>
            <strong>注意：此操作为软删除，数据可以恢复</strong>
          </p>
        </div>
      ),
      okText: '确认清空',
      okType: 'danger',
      cancelText: '取消',
      width: 500,
      onOk: () => {
        return new Promise((resolve, reject) => {
          dispatch(deleteAllStudents())
            .unwrap()
            .then((result) => {
              message.success(result.message || '学生信息清空成功')
              loadStudents()
              resolve()
            })
            .catch(error => {
              message.error(error || '清空失败')
              reject(error)
            })
        })
      }
    })
  }

  // 永久删除所有学生
  const handlePermanentDeleteAll = () => {
    Modal.confirm({
      title: '🚨 极度危险操作确认',
      content: (
        <div>
          <p style={{ color: '#ff4d4f', fontWeight: 'bold', fontSize: '16px' }}>
            ⚠️ 您确定要永久删除所有学生信息吗？
          </p>
          <div style={{ background: '#fff2f0', padding: '12px', borderRadius: '6px', margin: '12px 0' }}>
            <p style={{ color: '#ff4d4f', fontWeight: 'bold', margin: 0 }}>
              此操作将永久删除数据库中的所有学生记录！
            </p>
          </div>
          <p>将被永久删除的数据包括：</p>
          <ul style={{ marginLeft: 20, color: '#666' }}>
            <li>所有学生的基本信息</li>
            <li>学生的班级关联关系</li>
            <li>相关的体测成绩数据</li>
            <li>历史记录和备份数据</li>
          </ul>
          <p style={{ color: '#ff4d4f', fontWeight: 'bold', fontSize: '14px' }}>
            ⚠️ 此操作不可恢复，请三思而后行！
          </p>
        </div>
      ),
      okText: '我确认永久删除',
      okType: 'danger',
      cancelText: '取消',
      width: 600,
      onOk: () => {
        return new Promise((resolve, reject) => {
          dispatch(permanentlyDeleteAllStudents())
            .unwrap()
            .then((result) => {
              message.success(result.message || '学生信息永久删除成功')
              loadStudents()
              resolve()
            })
            .catch(error => {
              message.error(error || '永久删除失败')
              reject(error)
            })
        })
      }
    })
  }

  // 处理表单提交
  const handleSubmit = async (values) => {
    try {
      // 处理日期格式和字段映射 - 只提交Student模型中实际存在的字段
      const submitData = {
        real_name: values.real_name,
        gender: values.gender,
        birth_date: values.birth_date ? values.birth_date.format('YYYY-MM-DD') : null,
        ethnicity: values.ethnicity || '汉族',
        id_card: values.id_card || null,
        student_no: values.student_no || null,
        education_id: values.education_id || null,
        home_address: values.home_address || null,
        status: values.status || 'active'
        // 移除了非Student模型字段：grade_code, class_code, class_name, origin
        // 这些字段是从班级关系中派生的，不应该直接提交到Student API
      }

      console.log('提交的学生数据:', submitData)
      console.log('表单原始值:', values)
      console.log('编辑中的学生ID:', editingStudentId)
      console.log('Redux中的selectedStudent:', students.selectedStudent)

      if (modalType === 'create') {
        const result = await dispatch(createStudent(submitData)).unwrap()
        console.log('创建结果:', result)
        message.success('学生创建成功')
      } else {
        const result = await dispatch(updateStudent({
          studentId: editingStudentId, // 使用本地状态的学生ID
          studentData: submitData
        })).unwrap()
        console.log('更新结果:', result)
        message.success('学生更新成功')
      }

      setIsModalVisible(false)
      setEditingStudentId(null) // 清除编辑中的学生ID
      form.resetFields()
      loadStudents() // 刷新列表
      fetchStatistics() // 刷新统计数据
    } catch (error) {
      console.error('表单提交失败:', error)
      message.error(`操作失败: ${error}`)
    }
  }

  // 处理搜索
  const handleSearch = () => {
    loadStudents({ page: 1 }) // 搜索时重置到第一页
  }

  // 处理分页变化
  const handleTableChange = (pagination, filters, sorter) => {
    const params = {
      page: pagination.current,
      page_size: pagination.pageSize
    }

    // 处理多选过滤器 - 现在后端完全支持
    if (filters.gender && filters.gender.length > 0) {
      params.gender = Array.isArray(filters.gender) ? filters.gender.join(',') : filters.gender
    }

    // 年级过滤 - 支持多选
    if (filters.grade_code && filters.grade_code.length > 0) {
      if (Array.isArray(filters.grade_code)) {
        // 多选：使用grade_codes参数
        params.grade_codes = filters.grade_code.join(',')
      } else {
        // 单选：使用grade_code参数
        params.grade_code = filters.grade_code
      }
    }

    // 班级过滤 - 支持多选
    if (filters.class_code && filters.class_code.length > 0) {
      if (Array.isArray(filters.class_code)) {
        // 多选：使用class_codes参数
        params.class_codes = filters.class_code.join(',')
      } else {
        // 单选：使用class_code参数
        params.class_code = filters.class_code
      }
    }

    if (filters.ethnicity && filters.ethnicity.length > 0) {
      params.ethnicity = Array.isArray(filters.ethnicity) ? filters.ethnicity.join(',') : filters.ethnicity
    }
    if (filters.status && filters.status.length > 0) {
      params.status = Array.isArray(filters.status) ? filters.status.join(',') : filters.status
    }

    // 处理排序
    if (sorter.field) {
      params.sort_by = sorter.field
      params.sort_order = sorter.order === 'ascend' ? 'asc' : 'desc'
    }

    loadStudents(params)
  }

  // 处理导出
  const handleExport = async () => {
    try {
      console.log('开始导出学生数据...')
      message.loading({ content: '正在导出学生数据...', key: 'export' })

      // 调用后端导出API获取JSON数据
      const response = await academicService.students.export('excel')
      console.log('API响应:', response)
      console.log('response.data:', response.data)
      const exportItems = response.data?.data || []
      console.log('exportItems:', exportItems)

      if (exportItems.length === 0) {
        message.warning({ content: '没有可导出的学生数据', key: 'export' })
        return
      }

      // 构建导出数据
      const exportData = exportItems.map(item => ({
        '年级编号': item.grade_code || '',
        '班级编号': item.class_code || '',
        '班级名称': item.class_name || '',
        '学籍号': item.student_no || '',
        '民族代码': item.ethnicity_code || '1',
        '姓名': item.student_name || '',
        '性别': item.gender_code || '',
        '出生日期': item.birth_date || '',
        '家庭住址': item.home_address || '',
        '身份证号': item.id_card || '',
        '教育ID': item.education_id || ''
      }))

      // 创建工作簿
      const ws = XLSX.utils.json_to_sheet(exportData)
      const wb = XLSX.utils.book_new()
      XLSX.utils.book_append_sheet(wb, ws, '学生信息')

      // 设置列宽
      ws['!cols'] = [
        { wch: 8 },  // 年级编号
        { wch: 10 }, // 班级编号
        { wch: 12 }, // 班级名称
        { wch: 22 }, // 学籍号
        { wch: 8 },  // 民族代码
        { wch: 10 }, // 姓名
        { wch: 6 },  // 性别
        { wch: 12 }, // 出生日期
        { wch: 30 }, // 家庭住址
        { wch: 20 }, // 身份证号
        { wch: 20 }  // 教育ID
      ]

      // 生成文件名
      const now = dayjs().format('YYYYMMDD_HHmmss')
      const fileName = `学生信息_${now}.xlsx`

      // 下载文件
      XLSX.writeFile(wb, fileName)
      message.success({ content: `导出成功：${exportData.length} 条记录`, key: 'export' })
    } catch (error) {
      console.error('导出失败:', error)
      message.error({ content: `导出失败: ${error.response?.data?.detail || error.message}`, key: 'export' })
    }
  }

  return (
    <div className="page-container fade-in-up">
      <div className="page-header">
        <h1 className="page-title">学生管理</h1>
        <p className="page-description">
          管理学生信息、档案和班级分配
        </p>
      </div>

      <div className="page-content">
        {/* 搜索和操作区域 */}
        <Card style={{ marginBottom: '16px' }}>
          <Row gutter={[16, 16]} align="middle">
            <Col xs={24} sm={12} md={8} lg={6}>
              <Input
                placeholder="搜索学生姓名、学籍号、教育ID"
                allowClear
                value={searchText}
                onChange={(e) => setSearchText(e.target.value)}
                onPressEnter={handleSearch}
                prefix={<SearchOutlined />}
              />
            </Col>

            <Col xs={12} sm={8} md={4} lg={3}>
              <AcademicYearSelector
                value={currentYear || undefined}
                onChange={(value) => {
                  setTemporaryYear(value)
                  loadStudents({ page: 1, academic_year: value === 'all' ? '' : value })
                }}
                showAllOption={true}
                style={{ width: '100%' }}
              />
            </Col>
            {isUsingTempYear && (
              <Col>
                <Tag color="orange">临时切换</Tag>
              </Col>
            )}

            <Col xs={24} sm={12} md={8} lg={6}>
              <Space wrap>
                <Button type="primary" icon={<SearchOutlined />} onClick={handleSearch}>
                  搜索
                </Button>
                <Button onClick={() => {
                  setSearchText('')
                  setFilterGrade('')
                  setFilterClass('')
                  setFilterGender('')
                  setTemporaryYear(null)
                  loadStudents({ page: 1 })
                }}>
                  重置
                </Button>
                <Button icon={<ReloadOutlined />} onClick={() => loadStudents({ academic_year: currentYear })}>
                  刷新
                </Button>
              </Space>
            </Col>

            <Col xs={24} sm={12} md={8} lg={12} style={{ textAlign: 'right' }}>
              <Space wrap>
                <Button type="primary" icon={<PlusOutlined />} onClick={handleCreate}>
                  添加学生
                </Button>
                <Button
                  type="primary"
                  icon={<UploadOutlined />}
                  onClick={() => setSmartImportVisible(true)}
                >
                  智能导入
                </Button>
                <Button
                  icon={<DownloadOutlined />}
                  onClick={handleExport}
                >
                  导出数据
                </Button>
                <Button
                  danger
                  icon={<ClearOutlined />}
                  onClick={handleDeleteAll}
                  disabled={students.total === 0}
                >
                  清空学生
                </Button>
                <Button
                  danger
                  type="primary"
                  icon={<ExclamationCircleOutlined />}
                  onClick={handlePermanentDeleteAll}
                  disabled={students.total === 0}
                >
                  永久删除
                </Button>
              </Space>
            </Col>
          </Row>

          <Row style={{ marginTop: '8px' }}>
            <Col span={24} style={{ textAlign: 'right' }}>
              <div style={{ color: '#8c8c8c', fontSize: 14 }}>
                共 {students.total} 个学生
              </div>
            </Col>
          </Row>
        </Card>

        {/* 数据统计面板 */}
        <Card style={{ marginBottom: '16px' }} title="数据统计概览">
          <Row gutter={[16, 16]}>
            <Col xs={24} sm={12} md={6}>
              <div style={{ textAlign: 'center', padding: '16px', background: '#f0f9ff', borderRadius: '8px' }}>
                <div style={{ fontSize: '24px', fontWeight: 'bold', color: '#1890ff' }}>
                  {statistics.total}
                </div>
                <div style={{ color: '#666', marginTop: '4px' }}>学生总数</div>
              </div>
            </Col>
            <Col xs={24} sm={12} md={6}>
              <div style={{ textAlign: 'center', padding: '16px', background: '#f6ffed', borderRadius: '8px' }}>
                <div style={{ fontSize: '24px', fontWeight: 'bold', color: '#52c41a' }}>
                  {Object.keys(statistics.gradeStats).length}
                </div>
                <div style={{ color: '#666', marginTop: '4px' }}>年级数量</div>
              </div>
            </Col>
            <Col xs={24} sm={12} md={6}>
              <div style={{ textAlign: 'center', padding: '16px', background: '#fff2f0', borderRadius: '8px' }}>
                <div style={{ fontSize: '24px', fontWeight: 'bold', color: '#ff4d4f' }}>
                  {Object.keys(statistics.classStats).length}
                </div>
                <div style={{ color: '#666', marginTop: '4px' }}>班级数量</div>
              </div>
            </Col>
            <Col xs={24} sm={12} md={6}>
              <div style={{ textAlign: 'center', padding: '16px', background: '#f9f0ff', borderRadius: '8px' }}>
                <div style={{ fontSize: '24px', fontWeight: 'bold', color: '#722ed1' }}>
                  {Object.keys(statistics.ethnicityStats).length}
                </div>
                <div style={{ color: '#666', marginTop: '4px' }}>民族数量</div>
              </div>
            </Col>
          </Row>
        </Card>

        {/* 学生列表 - 按照V1的表格样式 */}
        <div className="enhanced-table">
          <Table
            columns={columns}
            dataSource={students.items}
            rowKey="id"
            loading={students.loading}
            onChange={handleTableChange}
            pagination={{
              current: students.page,
              pageSize: students.pageSize,
              total: students.total,
              showSizeChanger: true,
              showQuickJumper: true,
              showTotal: (total) => `共 ${total} 条记录`,
              onChange: (page, pageSize) => {
                loadStudents({ page, page_size: pageSize })
              }
            }}
            scroll={{
              x: 1600,  // 增加50px缓冲
              y: 'calc(100vh - 500px)',
              scrollToFirstRowOnChange: true
            }}
          />
        </div>
      </div>

      {/* 创建/编辑学生模态框 - 完全按照V1的表单结构 */}
      <Modal
        title={modalType === 'create' ? '添加学生' : '编辑学生'}
        open={isModalVisible}
        onCancel={() => {
          setIsModalVisible(false)
          setEditingStudentId(null) // 清除编辑中的学生ID
          form.resetFields()
        }}
        onOk={() => form.submit()}
        width={800}
        confirmLoading={students.loading}
        className="enhanced-modal"
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
          className="enhanced-form"
        >
          {/* 第一行：姓名和性别 */}
          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="real_name"
                label="姓名"
                rules={[{ required: true, message: '请输入学生姓名!' }]}
              >
                <Input placeholder="请输入学生姓名" />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="gender"
                label="性别"
                rules={[{ required: true, message: '请选择性别!' }]}
              >
                <Select placeholder="请选择性别">
                  <Option value="male">男</Option>
                  <Option value="female">女</Option>
                </Select>
              </Form.Item>
            </Col>
          </Row>

          {/* 第二行：学籍号和教育ID */}
          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="student_no"
                label="学籍号"
                rules={[{ required: true, message: '请输入学籍号!' }]}
              >
                <Input placeholder="请输入学籍号" />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="education_id"
                label="教育ID"
              >
                <Input placeholder="请输入教育ID（可选）" />
              </Form.Item>
            </Col>
          </Row>

          {/* 第三行：出生日期和民族 */}
          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="birth_date"
                label="出生日期"
                rules={[{ required: true, message: '请选择出生日期!' }]}
              >
                <DatePicker
                  placeholder="请选择出生日期"
                  style={{ width: '100%' }}
                  format="YYYY-MM-DD"
                />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="ethnicity"
                label="民族"
                initialValue="汉族"
              >
                <Select placeholder="请选择民族">
                  <Option value="汉族">汉族</Option>
                  <Option value="蒙古族">蒙古族</Option>
                  <Option value="回族">回族</Option>
                  <Option value="藏族">藏族</Option>
                  <Option value="维吾尔族">维吾尔族</Option>
                  <Option value="苗族">苗族</Option>
                  <Option value="彝族">彝族</Option>
                  <Option value="壮族">壮族</Option>
                  <Option value="布依族">布依族</Option>
                  <Option value="朝鲜族">朝鲜族</Option>
                  <Option value="满族">满族</Option>
                  <Option value="侗族">侗族</Option>
                  <Option value="瑶族">瑶族</Option>
                  <Option value="白族">白族</Option>
                  <Option value="土家族">土家族</Option>
                  <Option value="哈尼族">哈尼族</Option>
                  <Option value="哈萨克族">哈萨克族</Option>
                  <Option value="傣族">傣族</Option>
                  <Option value="黎族">黎族</Option>
                  <Option value="傈僳族">傈僳族</Option>
                  <Option value="佤族">佤族</Option>
                  <Option value="畲族">畲族</Option>
                  <Option value="高山族">高山族</Option>
                  <Option value="拉祜族">拉祜族</Option>
                  <Option value="水族">水族</Option>
                  <Option value="东乡族">东乡族</Option>
                  <Option value="纳西族">纳西族</Option>
                  <Option value="景颇族">景颇族</Option>
                  <Option value="柯尔克孜族">柯尔克孜族</Option>
                  <Option value="土族">土族</Option>
                  <Option value="达斡尔族">达斡尔族</Option>
                  <Option value="仫佬族">仫佬族</Option>
                  <Option value="羌族">羌族</Option>
                  <Option value="布朗族">布朗族</Option>
                  <Option value="撒拉族">撒拉族</Option>
                  <Option value="毛南族">毛南族</Option>
                  <Option value="仡佬族">仡佬族</Option>
                  <Option value="锡伯族">锡伯族</Option>
                  <Option value="阿昌族">阿昌族</Option>
                  <Option value="普米族">普米族</Option>
                  <Option value="塔吉克族">塔吉克族</Option>
                  <Option value="怒族">怒族</Option>
                  <Option value="乌孜别克族">乌孜别克族</Option>
                  <Option value="俄罗斯族">俄罗斯族</Option>
                  <Option value="鄂温克族">鄂温克族</Option>
                  <Option value="德昂族">德昂族</Option>
                  <Option value="保安族">保安族</Option>
                  <Option value="裕固族">裕固族</Option>
                  <Option value="京族">京族</Option>
                  <Option value="塔塔尔族">塔塔尔族</Option>
                  <Option value="独龙族">独龙族</Option>
                  <Option value="鄂伦春族">鄂伦春族</Option>
                  <Option value="赫哲族">赫哲族</Option>
                  <Option value="门巴族">门巴族</Option>
                  <Option value="珞巴族">珞巴族</Option>
                  <Option value="基诺族">基诺族</Option>
                </Select>
              </Form.Item>
            </Col>
          </Row>

          {/* 第四行：身份证号和状态 */}
          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="id_card"
                label="身份证号"
              >
                <Input placeholder="请输入身份证号" maxLength={18} />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="status"
                label="状态"
                initialValue="active"
              >
                <Select placeholder="请选择状态">
                  <Option value="active">在学</Option>
                  <Option value="inactive">离校</Option>
                  <Option value="graduated">已毕业</Option>
                  <Option value="transferred">转学</Option>
                  <Option value="suspended">休学</Option>
                </Select>
              </Form.Item>
            </Col>
          </Row>

          {/* 第五行：家庭住址 */}
          <Row gutter={16}>
            <Col span={24}>
              <Form.Item
                name="home_address"
                label="家庭住址"
              >
                <TextArea placeholder="请输入家庭住址" rows={2} />
              </Form.Item>
            </Col>
          </Row>

          {/* 班级分配（仅创建时显示） */}
          {modalType === 'create' && (
            <Row gutter={16}>
              <Col span={24}>
                <Form.Item
                  name="class_id"
                  label="分配班级（可选）"
                >
                  <Select
                    placeholder="请选择班级（可选，创建后可单独分配）"
                    showSearch
                    allowClear
                    filterOption={(input, option) =>
                      option.children.toLowerCase().indexOf(input.toLowerCase()) >= 0
                    }
                  >
                    {classes.items.map(cls => (
                      <Option key={cls.id} value={cls.id}>
                        {cls.class_name}
                      </Option>
                    ))}
                  </Select>
                </Form.Item>
              </Col>
            </Row>
          )}
        </Form>
      </Modal>

      {/* 智能导入Modal */}
      <Modal
        title="智能学生数据导入"
        open={smartImportVisible}
        onCancel={() => {
          setSmartImportVisible(false)
          resetSmartImport()
        }}
        footer={null}
        width={900}
        destroyOnClose
      >
        <Card bordered={false}>
          {importStep === 0 && (
            <>
              <Typography.Title level={4}>学生数据智能导入</Typography.Title>
              <Alert
                message="三种导入模式 + 索引字段选择"
                description={
                  <div>
                    <p><strong>导入模式说明：</strong></p>
                    <ul style={{ marginLeft: 20, marginTop: 5, marginBottom: 10 }}>
                      <li><strong>增量导入：</strong>只添加Excel中不存在的新学生，已存在的学生跳过</li>
                      <li><strong>填充数据：</strong>只为已存在的学生填充空字段（如教育ID、家庭住址），不创建新学生，不覆盖已有数据</li>
                      <li><strong style={{ color: '#ff4d4f' }}>覆盖导入：</strong>⚠️ 先清空所有现有学生，然后导入新数据（谨慎使用）</li>
                    </ul>
                    <p><strong>索引字段：</strong>用于匹配学生的唯一标识，可选择"学籍号"或"教育ID"</p>
                    <p style={{ marginTop: 8, color: '#666' }}>💡 提示：学籍号格式为G+身份证号，系统会自动提取出生日期、性别、籍贯等信息</p>
                  </div>
                }
                type="info"
                showIcon
                style={{ marginBottom: 20 }}
              />

              <Space direction="vertical" style={{ width: '100%' }}>
                <div>
                  <Typography.Text strong>第一步：选择导入模式</Typography.Text>
                  <Radio.Group
                    value={importMode}
                    onChange={(e) => setImportMode(e.target.value)}
                    style={{ marginTop: 10, width: '100%' }}
                  >
                    <Space direction="vertical" style={{ width: '100%' }}>
                      {importModeOptions.map(option => (
                        <Radio key={option.value} value={option.value}>
                          <div>
                            <Typography.Text strong style={{ color: option.value === 'replace' ? '#ff4d4f' : 'inherit' }}>
                              {option.label}
                            </Typography.Text>
                            <br />
                            <Typography.Text type="secondary" style={{ fontSize: '12px' }}>
                              {option.description}
                            </Typography.Text>
                          </div>
                        </Radio>
                      ))}
                    </Space>
                  </Radio.Group>
                </div>

                <div style={{ marginTop: 20 }}>
                  <Typography.Text strong>索引字段（用于匹配学生）</Typography.Text>
                  <div style={{ marginTop: 10 }}>
                    <Radio.Group
                      value={indexField}
                      onChange={(e) => setIndexField(e.target.value)}
                    >
                      <Space direction="vertical" style={{ width: '100%' }}>
                        {indexFieldOptions.map(option => (
                          <Radio key={option.value} value={option.value}>
                            <div>
                              <Typography.Text strong>{option.label}</Typography.Text>
                              <br />
                              <Typography.Text type="secondary" style={{ fontSize: '12px' }}>
                                {option.description}
                              </Typography.Text>
                            </div>
                          </Radio>
                        ))}
                      </Space>
                    </Radio.Group>
                  </div>
                </div>

                <div style={{ marginTop: 20 }}>
                  <Typography.Text strong>班级管理选项</Typography.Text>
                  <div style={{ marginTop: 10 }}>
                    <Radio.Group
                      value={autoCreateClasses}
                      onChange={(e) => setAutoCreateClasses(e.target.value)}
                    >
                      <Radio value={true}>
                        <div>
                          <Typography.Text strong>自动创建班级</Typography.Text>
                          <br />
                          <Typography.Text type="secondary" style={{ fontSize: '12px' }}>
                            从学生数据中自动提取年级和班级信息，创建不存在的班级
                          </Typography.Text>
                        </div>
                      </Radio>
                      <Radio value={false}>
                        <div>
                          <Typography.Text strong>仅导入学生</Typography.Text>
                          <br />
                          <Typography.Text type="secondary" style={{ fontSize: '12px' }}>
                            只导入学生数据，不自动创建班级
                          </Typography.Text>
                        </div>
                      </Radio>
                    </Radio.Group>
                  </div>
                </div>

                <Divider />

                <div>
                  <Typography.Text strong>第二步：上传Excel文件</Typography.Text>
                  <div style={{ marginTop: 10 }}>
                    <Upload
                      name="file"
                      accept=".xlsx, .xls"
                      beforeUpload={handleSmartFileUpload}
                      showUploadList={false}
                    >
                      <Button icon={<UploadOutlined />} size="large">
                        选择Excel文件
                      </Button>
                    </Upload>
                  </div>
                </div>
              </Space>
            </>
          )}

          {importStep === 1 && (
            <>
              <Typography.Title level={4}>字段映射配置</Typography.Title>
              <Alert
                message={`当前导入模式：${importModeOptions.find(opt => opt.value === importMode)?.label}`}
                description={importModeOptions.find(opt => opt.value === importMode)?.description}
                type="info"
                showIcon
                style={{ marginBottom: 20 }}
              />

              <div style={{ marginBottom: 20 }}>
                <Typography.Title level={5}>数据预览（前5行）</Typography.Title>
                <Table
                  columns={excelHeaders.map(header => ({
                    title: header,
                    dataIndex: header,
                    key: header,
                    width: 120,
                    ellipsis: true
                  }))}
                  dataSource={previewData.map((item, index) => ({ ...item, key: index }))}
                  pagination={false}
                  scroll={{ x: 800, y: 200 }}
                  size="small"
                />
              </div>

              <div>
                <Typography.Title level={5}>字段映射配置</Typography.Title>
                <Alert
                  message="学籍号信息自动提取"
                  description="如果映射了学籍号字段，系统将自动从学籍号中提取身份证信息（出生日期、性别、籍贯），无需单独映射这些字段"
                  type="success"
                  showIcon
                  style={{ marginBottom: 16 }}
                />
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
                  {systemFields.map(field => (
                    <div key={field.key} style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                      <Typography.Text strong style={{ minWidth: 80, color: field.required ? '#ff4d4f' : 'inherit' }}>
                        {field.title}{field.required && ' *'}:
                      </Typography.Text>
                      <Select
                        placeholder="请选择Excel列"
                        value={mappingConfig[field.key] || ''}
                        onChange={(value) => setMappingConfig(prev => ({ ...prev, [field.key]: value }))}
                        style={{ width: '100%' }}
                        status={field.required && !mappingConfig[field.key] ? 'error' : ''}
                      >
                        <Select.Option value="">不映射</Select.Option>
                        {excelHeaders.map(header => (
                          <Select.Option key={header} value={header}>{header}</Select.Option>
                        ))}
                      </Select>
                    </div>
                  ))}
                </div>
              </div>

              <div style={{ marginTop: 30, display: 'flex', gap: 10 }}>
                <Button onClick={() => setImportStep(0)}>上一步</Button>
                <Button type="primary" onClick={handleSmartImport} loading={importing}>
                  {importing ? '导入中...' : '开始导入'}
                </Button>
              </div>

              {importing && (
                <div style={{ marginTop: 20 }}>
                  <Progress percent={importProgress} status="active" />
                  <Typography.Text type="secondary" style={{ display: 'block', marginTop: 10 }}>
                    正在智能处理数据，请稍候...
                  </Typography.Text>
                </div>
              )}
            </>
          )}

          {importStep === 2 && importResults && (
            <div style={{ textAlign: 'center', padding: 20 }}>
              <div style={{ fontSize: 48, marginBottom: 20 }}>✅</div>
              <Typography.Title level={4}>数据导入完成！</Typography.Title>

              <div style={{ marginTop: 20, textAlign: 'left' }}>
                <Typography.Title level={5}>导入结果统计：</Typography.Title>
                <div style={{ background: '#f5f5f5', padding: 16, borderRadius: 8 }}>
                  <p><Typography.Text strong>总计处理：</Typography.Text> {importResults.total} 条记录</p>
                  <p><Typography.Text strong style={{ color: '#52c41a' }}>成功创建：</Typography.Text> {importResults.created} 条</p>
                  <p><Typography.Text strong style={{ color: '#1890ff' }}>成功更新：</Typography.Text> {importResults.updated} 条</p>
                  <p><Typography.Text strong style={{ color: '#faad14' }}>跳过重复：</Typography.Text> {importResults.skipped} 条</p>
                  <p><Typography.Text strong style={{ color: '#ff4d4f' }}>处理失败：</Typography.Text> {importResults.errors?.length || 0} 条</p>
                  {importResults.created_classes > 0 && (
                    <p><Typography.Text strong style={{ color: '#722ed1' }}>创建班级：</Typography.Text> {importResults.created_classes} 个</p>
                  )}
                  {importResults.relations_created > 0 && (
                    <p><Typography.Text strong style={{ color: '#13c2c2' }}>建立关联：</Typography.Text> {importResults.relations_created} 个</p>
                  )}
                </div>

                {importResults.errors?.length > 0 && (
                  <div style={{ marginTop: 16 }}>
                    <Typography.Title level={6}>错误详情：</Typography.Title>
                    <div style={{ maxHeight: 200, overflow: 'auto', background: '#fff2f0', padding: 12, borderRadius: 4 }}>
                      {importResults.errors.map((error, index) => (
                        <div key={index} style={{ marginBottom: 8 }}>
                          <Typography.Text type="danger">{error}</Typography.Text>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>

              <div style={{ marginTop: 30 }}>
                <Button type="primary" onClick={() => {
                  resetSmartImport()
                  setSmartImportVisible(false)
                }}>
                  关闭
                </Button>
                <Button onClick={resetSmartImport} style={{ marginLeft: 10 }}>
                  继续导入
                </Button>
              </div>
            </div>
          )}
        </Card>
      </Modal>
    </div>
  )
}

export default Students