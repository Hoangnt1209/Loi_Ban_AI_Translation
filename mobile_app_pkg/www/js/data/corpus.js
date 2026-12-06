/**
 * js/data/corpus.js
 * Cẩm nang nghiệp vụ Công an xã & Câu giao tiếp song ngữ theo Chữ Mông Việt Nam.
 * Kiến trúc Edge AI: Zipformer, Sailor2 và âm thanh phát lại.
 */

export const MVN_TONE_GUIDE = [
  ['z', 'zuz'],
  ['x', 'xix'],
  ['r', 'rươr'],
  ['v', 'vuv'],
  ['s', 'sơưs'],
  ['k', 'kuôk'],
  ['l', 'lul'],
  ['', 'Thanh không'],
].map(([letter, name]) => ({
  toneLetter: letter ? '-' + letter : '∅',
  toneName: letter ? 'Thanh ' + name : name,
  description: letter ? 'Ký hiệu ' + letter + ' đặt ở cuối âm tiết.' : 'Âm tiết không có chữ cuối để ghi thanh.',
}));

export const CORPUS_DATA = [
  {
    "id": "c_01",
    "category": "giay_to",
    "vi": "Bác cho chúng tôi kiểm tra thẻ Căn cước công dân.",
    "hmong": "Thor zơưs muôx thẻ căn cước trâu pêz sêiz đuz.",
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
    "hmong": "Tuk tsưr tsêr hâur côx tsêr zos lênhx tưs?",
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
    "vi": "Đường đến xã Nguyễn Huệ bị ngập.",
    "hmong": "Cêr muk xar Nguyễn Huệ trâus đêx ngaz.",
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
