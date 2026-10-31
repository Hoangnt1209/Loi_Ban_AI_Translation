/**
 * js/data/corpus.js
 * Cẩm nang nghiệp vụ Công an xã & 27 Câu giao tiếp song ngữ chuẩn (MVN).
 * Kiến trúc Edge AI: Zipformer -> Qwen-1.5B -> VITS.
 */

export const RPA_PHONETIC_GUIDE = [
  {
    toneLetter: '-z',
    toneName: 'Thanh Sắc Cao',
    pitchIcon: '↗️',
    pitchContour: 'Cao vút · Âm bổng',
    pitchNumber: '55',
    badgeBg: 'linear-gradient(135deg, #c2410c 0%, #ea580c 100%)',
    badgeBorder: '#9a3412',
    accentColor: '#c2410c',
    description: 'Phát âm ở âm vực cao nhất, trong và căng. Tương tự dấu sắc bổng trong tiếng Việt.',
    sampleWord: 'Pêz',
    samplePhonetic: 'Pế (sắc cao)',
    meaning: 'Chúng tôi / Số 3',
    exampleSentence: 'Pêz zos công an xã Nguyễn Huệ.',
    exampleMeaning: 'Chúng tôi là Công an xã Nguyễn Huệ.',
    audioId: 'vits_msg_init_greeting',
  },
  {
    toneLetter: '-x',
    toneName: 'Thanh Huyền Trầm',
    pitchIcon: '↘️',
    pitchContour: 'Hạ sâu · Âm trầm',
    pitchNumber: '22',
    badgeBg: 'linear-gradient(135deg, #0f766e 0%, #14b8a6 100%)',
    badgeBorder: '#115e59',
    accentColor: '#0f766e',
    description: 'Bắt đầu ở âm vực trung bình rồi hạ thấp giọng xuống sâu và êm như dấu huyền.',
    sampleWord: 'Nhox',
    samplePhonetic: 'Nhò (huyền trầm)',
    meaning: 'Ở / Sinh sống / Chào',
    exampleSentence: 'Nhox zôngx pêx xênhv!',
    exampleMeaning: 'Xin chào bà con nhân dân!',
    audioId: 'vits_dict_c_01',
  },
  {
    toneLetter: '-v',
    toneName: 'Thanh Hỏi Lượn',
    pitchIcon: '⤴️',
    pitchContour: 'Lượn từ giữa lên cao',
    pitchNumber: '35',
    badgeBg: 'linear-gradient(135deg, #1d4ed8 0%, #3b82f6 100%)',
    badgeBorder: '#1e40af',
    accentColor: '#1d4ed8',
    description: 'Giọng điệu lượn từ thấp vút lên cao, mang sắc thái hỏi han, bay bổng đặc trưng tiếng Mông.',
    sampleWord: 'Cuv / Pêx xênhv',
    samplePhonetic: 'Cũ (hỏi vút)',
    meaning: 'Tôi / Bà con nhân dân',
    exampleSentence: 'Cuv zos cán bộ công an xã.',
    exampleMeaning: 'Tôi là cán bộ công an xã.',
    audioId: 'vits_qp_002',
  },
  {
    toneLetter: '-s',
    toneName: 'Thanh Nặng Ngắn',
    pitchIcon: '⚡',
    pitchContour: 'Hạ dốc · Ngắt dứt khoát',
    pitchNumber: '31',
    badgeBg: 'linear-gradient(135deg, #6d28d9 0%, #8b5cf6 100%)',
    badgeBorder: '#5b21b6',
    accentColor: '#6d28d9',
    description: 'Giọng trầm thấp, ngắn và buông dứt khoát như dấu nặng ngắt trong tiếng Việt.',
    sampleWord: 'Cox / Zos',
    samplePhonetic: 'Cọ (nặng ngắt)',
    meaning: 'Bác / Bạn / Là',
    exampleSentence: 'Cox muk qhov tưs tuôx?',
    exampleMeaning: 'Bác đi đâu về đấy?',
    audioId: 'vits_dict_c_27',
  },
  {
    toneLetter: '-r',
    toneName: 'Thanh Thở Sâu',
    pitchIcon: '🌬️',
    pitchContour: 'Trầm thở · Breathy Voice',
    pitchNumber: '213',
    badgeBg: 'linear-gradient(135deg, #b45309 0%, #f59e0b 100%)',
    badgeBorder: '#92400e',
    accentColor: '#b45309',
    description: 'Đặc trưng riêng biệt của tiếng Mông: phát âm trầm kèm luồng hơi thở thở sâu từ cuống họng.',
    sampleWord: 'Cêr / Tsêr',
    samplePhonetic: 'Cê (thở sâu)',
    meaning: 'Đường đi / Nhà ở',
    exampleSentence: 'Muk cêr roob nqêx tsuv cev faz.',
    exampleMeaning: 'Đi đường đèo dốc phải cẩn thận.',
    audioId: 'vits_dict_c_06',
  },
  {
    toneLetter: '-k',
    toneName: 'Thanh Ngắt Nghẽn',
    pitchIcon: '🛑',
    pitchContour: 'Trầm ngắt · Khép thanh quản',
    pitchNumber: '21ʔ',
    badgeBg: 'linear-gradient(135deg, #be123c 0%, #f43f5e 100%)',
    badgeBorder: '#9f1239',
    accentColor: '#be123c',
    description: 'Hạ giọng rất thấp và đột ngột khép nắp thanh môn tạo độ giật dứt khoát.',
    sampleWord: 'Tsâuk / Tas',
    samplePhonetic: 'Trau (nghẽn giật)',
    meaning: 'Cảm ơn / Xong xuôi',
    exampleSentence: 'Uô tsâuk cox tưz đros công an uô cê.',
    exampleMeaning: 'Cảm ơn bác đã phối hợp cùng Công an.',
    audioId: 'vits_dict_c_02',
  },
  {
    toneLetter: '-l',
    toneName: 'Thanh Lửng Lơ',
    pitchIcon: '〰️',
    pitchContour: 'Ngân dài lửng lơ',
    pitchNumber: '33~',
    badgeBg: 'linear-gradient(135deg, #047857 0%, #10b981 100%)',
    badgeBorder: '#065f46',
    accentColor: '#047857',
    description: 'Cao độ giữ ở mức trung bình và hơi ngân dài ra, tạo âm sắc thân thiện, trìu mến.',
    sampleWord: 'Pêx / Nênhs',
    samplePhonetic: 'Pê (ngân lửng)',
    meaning: 'Bà con bản làng',
    exampleSentence: 'Pêx xênhv hauv jêx jok.',
    exampleMeaning: 'Bà con trong bản làng.',
    audioId: 'vits_ex_001',
  },
  {
    toneLetter: '∅',
    toneName: 'Thanh Bằng Tự Nhiên',
    pitchIcon: '➡️',
    pitchContour: 'Ngang đều phẳng',
    pitchNumber: '33',
    badgeBg: 'linear-gradient(135deg, #334155 0%, #64748b 100%)',
    badgeBorder: '#1e293b',
    accentColor: '#334155',
    description: 'Từ không có phụ âm cuối chỉ thanh điệu. Đọc ngang bằng, đều giọng như từ không dấu tiếng Việt.',
    sampleWord: 'Uô / Cai',
    samplePhonetic: 'Uô (bằng phẳng)',
    meaning: 'Làm / Pháp luật / Quy tắc',
    exampleSentence: 'Txoj cai pháp luật.',
    exampleMeaning: 'Quy định của pháp luật.',
    audioId: 'vits_dict_c_23',
  },
];

export const CORPUS_DATA = [
  {
    "id": "c_01",
    "category": "giay_to",
    "vi": "Bác cho chúng tôi kiểm tra thẻ Căn cước công dân.",
    "hmong": "Thov zơưs muôx thẻ căn cước râu pêz saiz đuz.",
    "phonetic": "thò dớ muô thẻ căn cước rau pế xài đù",
    "scenario": "Kiểm tra thẻ Căn cước công dân gắn chip khi tuần tra hoặc tiếp dân.",
    "audioId": "vits_dict_c_01"
  },
  {
    "id": "c_02",
    "category": "giay_to",
    "vi": "Bác cài ứng dụng VNeID trên điện thoại để làm thủ tục giấy tờ.",
    "hmong": "Zơưs nruab ứng dụng VNeID trâu xov tông chiê uô hâux lưv.",
    "phonetic": "dớ nrua ứng dụng VNeID rau xố tông tria uô hẩu lừ",
    "scenario": "Hướng dẫn bà con cài đặt định danh điện tử VNeID.",
    "audioId": "vits_dict_c_02"
  },
  {
    "id": "c_03",
    "category": "giay_to",
    "vi": "Làm thẻ Căn cước công dân cần mang theo giấy khai sinh.",
    "hmong": "Uô thẻ căn cước tsuv muôx ntơưr yug mênhuôr.",
    "phonetic": "uô thẻ căn cước trũ muô đơư dụ mên-nhuô",
    "scenario": "Hướng dẫn thủ tục cấp đổi CCCD cho công dân dưới 14 tuổi và người lớn.",
    "audioId": "vits_dict_c_03"
  },
  {
    "id": "c_04",
    "category": "giay_to",
    "vi": "Bác đọc họ tên và ngày tháng năm sinh để đối chiếu hồ sơ.",
    "hmong": "Cox qhia npe thiêz hnuz yug chiê pêz saiz.",
    "phonetic": "cọ khiả mpe thiê nú dụ tria pế xài",
    "scenario": "Xác minh thông tin công dân trên hệ thống Cơ sở dữ liệu quốc gia.",
    "audioId": "vits_dict_c_04"
  },
  {
    "id": "c_05",
    "category": "giay_to",
    "vi": "Bác kiểm tra lại thông tin rồi ký tên vào biên bản này.",
    "hmong": "Zơưs saiz npe tag zix sau npe trâu biên bản no.",
    "phonetic": "dớ xài mpe tag zix xao mpe rau biên bản no",
    "scenario": "Ký nhận biên bản làm việc hoặc biên bản hành chính.",
    "audioId": "vits_dict_c_05"
  },
  {
    "id": "c_06",
    "category": "cu_tru",
    "vi": "Có người ở nơi khác mới đến xóm ở nhờ phải khai báo tạm trú.",
    "hmong": "Muôx nênhs lơưv tuôx nhoz tsuv sau npe nhox trơưr qang.",
    "phonetic": "muô nềnh lờ tuô nhò trũ xao mpe nhò trơư cang",
    "scenario": "Quản lý nhân khẩu, đăng ký tạm trú cho khách lạ đến xóm.",
    "audioId": "vits_dict_c_06"
  },
  {
    "id": "c_07",
    "category": "cu_tru",
    "vi": "Thủ tục đăng ký thường trú làm tại Công an xã Nguyễn Huệ.",
    "hmong": "Sau npe nhox ruaj khov uô trâu Công an xã Nguyễn Huệ.",
    "phonetic": "xao mpe nhò rua khò uô rau Công an xã Nguyễn Huệ",
    "scenario": "Hướng dẫn giải quyết thủ tục đăng ký thường trú cho bà con.",
    "audioId": "vits_dict_c_07"
  },
  {
    "id": "c_08",
    "category": "cu_tru",
    "vi": "Bà con đi làm ăn xa bản cần khai báo tạm vắng.",
    "hmong": "Muk lơưr qang uô hâux lưv tsuv qhia trâu công an xã.",
    "phonetic": "mù lơư cang uô hẩu lừ trũ khiả rau công an xã",
    "scenario": "Quản lý công dân đi lao động ngoài tỉnh hoặc đi làm ăn xa.",
    "audioId": "vits_dict_c_08"
  },
  {
    "id": "c_09",
    "category": "cu_tru",
    "vi": "Gia đình bác hiện tại có bao nhiêu người đang ở nhà?",
    "hmong": "Cox tsêr muôx pêx tsăngx lênhx nênhs đaz nhoz tsêr?",
    "phonetic": "cọ trê muô pê trăng lềnh nềnh đa nhò trê",
    "scenario": "Rà soát số lượng nhân khẩu thực tế cư trú tại địa bàn.",
    "audioId": "vits_dict_c_09"
  },
  {
    "id": "c_10",
    "category": "cu_tru",
    "vi": "Ai là chủ hộ đứng tên trong gia đình của bác?",
    "hmong": "Tus tswv tsêr hauv cox tsêr zos lênhx tưs?",
    "phonetic": "tú trừ trê hảu cọ trê dò lềnh tư",
    "scenario": "Xác định chủ hộ phục vụ cập nhật dữ liệu dân cư.",
    "audioId": "vits_dict_c_10"
  },
  {
    "id": "c_11",
    "category": "phap_luat",
    "vi": "Nhà nước cấm dùng súng kíp, bác đem nộp cho Công an xã nhé.",
    "hmong": "Nhà nước cấm phom kws, zơưs chox tuôx nộp râu công an xã o.",
    "phonetic": "nhà nước cấm phom cừ, dớ tró tuô nộp rau công an xã o",
    "scenario": "Tuyên truyền vận động thu hồi súng kíp tự chế săn bắn.",
    "audioId": "vits_dict_c_11"
  },
  {
    "id": "c_12",
    "category": "phap_luat",
    "vi": "Tự giác giao nộp súng săn và pháo nổ sẽ không bị xử phạt.",
    "hmong": "Txaus siêz muôx phom thiêz pháo nộp ces tsik trâus phạt.",
    "phonetic": "trâu siê muô phom thiê pháo nộp chè trì trầu phạt",
    "scenario": "Chính sách khoan hồng của Nhà nước đối với người tự giác giao nộp vũ khí.",
    "audioId": "vits_dict_c_12"
  },
  {
    "id": "c_13",
    "category": "phap_luat",
    "vi": "Gia đình bị kẻ gian trộm cắp trâu bò hãy báo ngay cho Công an.",
    "hmong": "Trâus nênhs nyiaz nyuj lơưv, qhia trâu công an xã tsik lơưv.",
    "phonetic": "trầu nềnh nhĩ nyu lờ, khiả rau công an xã trì lờ",
    "scenario": "Tiếp nhận tin báo tội phạm trộm cắp tài sản của bà con.",
    "audioId": "vits_dict_c_13"
  },
  {
    "id": "c_14",
    "category": "phap_luat",
    "vi": "Có người lạ vào bản xúi giục đi xa phải báo cho Công an.",
    "hmong": "Muôx nênhs lơưv tuôx jok ntxias muk đêx, qhia trâu công an.",
    "phonetic": "muô nềnh lờ tuô dọ chìa mù đế, khiả rau công an",
    "scenario": "Cảnh giác phòng ngừa tội phạm mua bán người và lừa đảo qua biên giới.",
    "audioId": "vits_dict_c_14"
  },
  {
    "id": "c_15",
    "category": "phap_luat",
    "vi": "Bà con cảnh giác, không nghe lời kẻ xấu lừa đảo trên mạng.",
    "hmong": "Cev faz nênhs dag ntxias sâuv mạng xov tông, tsik trâus mloog.",
    "phonetic": "cọ fá nềnh đạ chìa sẩu mạng xố tông, trì trầu mloong",
    "scenario": "Tuyên truyền phòng chống lừa đảo chiếm đoạt tài sản qua mạng viễn thông.",
    "audioId": "vits_dict_c_15"
  },
  {
    "id": "c_16",
    "category": "ma_tuy",
    "vi": "Thuốc phiện và ma túy làm tan nát gia đình, hại sức khỏe.",
    "hmong": "Tshuaj yêx uô hại tsêr nênhs thiêz luz cev, tsik trâus đros.",
    "phonetic": "truả yềng uô hại trê nềnh thiê lù cọ, trì trầu đros",
    "scenario": "Tuyên truyền phòng chống hiểm họa ma túy và thuốc phiện.",
    "audioId": "vits_dict_c_16"
  },
  {
    "id": "c_17",
    "category": "ma_tuy",
    "vi": "Người nghiện ma túy hãy đến Công an xã để được giúp đỡ cai nghiện.",
    "hmong": "Nênhs hâu tshuaj yêx tuôx công an xã chiê tâu paz.",
    "phonetic": "nềnh hâu truả yềng tuô công an xã tria tâu pá",
    "scenario": "Vận động người nghiện tham gia các chương trình cai nghiện cộng đồng.",
    "audioId": "vits_dict_c_17"
  },
  {
    "id": "c_18",
    "category": "xuat_nhap_canh",
    "vi": "Vượt biên trái phép là vi phạm pháp luật và rất nguy hiểm.",
    "hmong": "Hla ciam têz zais zos txhaum cai thiêz trâus nguy hiểm.",
    "phonetic": "hla triam tế dài dò thầm cai thiê trầu nguy hiểm",
    "scenario": "Tuyên truyền phòng chống xuất nhập cảnh trái phép qua đường mòn biên giới.",
    "audioId": "vits_dict_c_18"
  },
  {
    "id": "c_19",
    "category": "xuat_nhap_canh",
    "vi": "Qua lại biên giới phải làm thủ tục giấy tờ đúng quy định.",
    "hmong": "Hla ciam têz rơưs cai tsuv uô lơưr quy định pháp luật.",
    "phonetic": "hla triam tế rớ cai trũ uô lơư quy định pháp luật",
    "scenario": "Hướng dẫn quy chế biên giới và xuất nhập cảnh hợp pháp.",
    "audioId": "vits_dict_c_19"
  },
  {
    "id": "c_20",
    "category": "phap_luat",
    "vi": "Chào bà con, hôm nay gia đình mình có khỏe không?",
    "hmong": "Nhox zôngx pêx xênhv, hnuz no tsêr nênhs nhox zôngx tâu?",
    "phonetic": "nhò dôông pê xệnh, nú no trê nềnh nhò dôông tâu",
    "scenario": "Câu chào hỏi xã giao thân tình khi cán bộ đến thăm hỏi bản làng.",
    "audioId": "vits_dict_c_20"
  },
  {
    "id": "c_21",
    "category": "phap_luat",
    "vi": "Tôi là cán bộ Công an phụ trách xóm này, có việc bác cứ báo tôi.",
    "hmong": "Cur zos công an phụ trách jok no, muôx việc đaz tsi zơưs qhia cur.",
    "phonetic": "cư dò công an phụ trách dọ no, muô việc đà chì dớ khiả cư",
    "scenario": "Cán bộ Công an xã giới thiệu phụ trách địa bàn.",
    "audioId": "vits_dict_c_21"
  },
  {
    "id": "c_22",
    "category": "phap_luat",
    "vi": "Cảm ơn bà con đã phối hợp tích cực cùng Công an xã.",
    "hmong": "Uô tsâuk pêx xênhv tưz đros công an xã uô cê zôngx.",
    "phonetic": "uô trau pê xệnh tứ đros công an xã uô cê dôông",
    "scenario": "Cảm ơn nhân dân sau buổi làm việc hoặc sau đợt phong trào.",
    "audioId": "vits_dict_c_22"
  },
  {
    "id": "c_23",
    "category": "phap_luat",
    "vi": "Mùa mưa đi đường đèo dốc sạt lở bà con phải cẩn thận.",
    "hmong": "Muk cêr roob nqêx ar sạt lở pêx xênhv tsuv cev faz.",
    "phonetic": "mù cê rông nqè ạ sạt lở pê xệnh trũ cọ fá",
    "scenario": "Nhắc nhở an toàn giao thông mùa mưa lũ trên địa bàn xã Nguyễn Huệ.",
    "audioId": "vits_dict_c_23"
  },
  {
    "id": "c_24",
    "category": "phap_luat",
    "vi": "Thủ tục hồ sơ đã làm xong rồi, bác có thể về nhà.",
    "hmong": "Hâux lưv hồ sơ uô tas lơưv, zơưs muk tsêr lo lơưv.",
    "phonetic": "hẩu lừ hồ sơ uô tag lờ, dớ mù trê lo lờ",
    "scenario": "Thông báo hoàn tất thủ tục hành chính tại bộ phận tiếp dân.",
    "audioId": "vits_dict_c_24"
  },
  {
    "id": "c_25",
    "category": "phap_luat",
    "vi": "Bác điền đầy đủ thông tin cá nhân vào tờ mẫu này.",
    "hmong": "Cox sau thông tin cá nhân trâu daim ntơưr no.",
    "phonetic": "cọ xao thông tin cá nhân rau đaim đơư no",
    "scenario": "Hướng dẫn kê khai biểu mẫu hồ sơ công an.",
    "audioId": "vits_dict_c_25"
  },
  {
    "id": "c_26",
    "category": "phap_luat",
    "vi": "Trụ sở Công an xã Nguyễn Huệ ở vị trí nào?",
    "hmong": "Trụ sở Công an xã Nguyễn Huệ nhoz qhov tưs?",
    "phonetic": "trụ sở Công an xã Nguyễn Huệ nhò khố tư",
    "scenario": "Hỏi đường và chỉ dẫn đến trụ sở làm việc của Công an xã.",
    "audioId": "vits_dict_c_26"
  },
  {
    "id": "c_27",
    "category": "phap_luat",
    "vi": "Cho tôi hỏi chỗ đi vệ sinh ở phía nào?",
    "hmong": "Chơưx tso zis nhoz qhov tưs?",
    "phonetic": "trờ tso dì nhò khố tư",
    "scenario": "Chỉ dẫn khu vệ sinh công cộng tại nhà văn hóa hoặc trụ sở xã.",
    "audioId": "vits_dict_c_27"
  }
];

export function searchCorpus(query, category = 'all') {
  if (!query && category === 'all') {
    return CORPUS_DATA;
  }
  const q = normalizeSearchText(query || '');
  return CORPUS_DATA.filter(item => {
    const matchCat = (category === 'all' || item.category === category);
    if (!matchCat) return false;
    if (!q) return true;
    return normalizeSearchText(item.vi).includes(q) ||
           normalizeSearchText(item.hmong).includes(q) ||
           normalizeSearchText(item.phonetic).includes(q) ||
           normalizeSearchText(item.scenario || '').includes(q);
  });
}

export function normalizeSearchText(str) {
  if (!str) return '';
  return str.toLowerCase()
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/đ/g, 'd')
    .trim();
}
