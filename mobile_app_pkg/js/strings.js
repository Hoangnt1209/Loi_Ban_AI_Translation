/**
 * js/strings.js
 * Vietnamese UI strings for the entire MôngLink application.
 * All user-facing texts are centralized here for easy review and future localization.
 */

export const STRINGS = {
  appTitle: 'Lời Bản',
  appSubtitle: 'Phiên dịch tiếng Mông xã Nguyễn Huệ',
  appVersion: 'Phiên bản v0.1 (Ngoại tuyến)',
  app: {
    name: 'Lời Bản',
    title: 'Lời Bản',
    subtitle: 'Phiên dịch tiếng Mông xã Nguyễn Huệ',
    version: 'v0.1',
  },
  tabs: {
    chat: 'Hội thoại',
    dictionary: 'Từ điển',
    broadcast: 'Phát loa',
    settings: 'Cài đặt',
  },
  direction: {
    police: 'Công an xã',
    villager: 'Bà con nhân dân',
    policeGreeting: 'Chào bà con, chúng tôi là Công an xã Nguyễn Huệ.',
    viToHmong: 'Việt → Mông',
    hmongToVi: 'Mông → Việt',
    listeningOfficer: 'Đang lắng nghe Cán bộ...',
    listeningVillager: 'Đang lắng nghe Bà con...',
    roleOfficer: 'Cán bộ Công an',
    roleVillager: 'Người dân',
  },
  roles: {
    police: 'Công an xã',
    villager: 'Bà con nhân dân',
    policeGreeting: 'Chào bà con, chúng tôi là Công an xã Nguyễn Huệ.',
    viToHmong: 'Việt → Mông',
    hmongToVi: 'Mông → Việt',
    listeningOfficer: 'Đang lắng nghe Cán bộ...',
    listeningVillager: 'Đang lắng nghe Bà con...',
    roleOfficer: 'Cán bộ Công an',
    roleVillager: 'Người dân',
  },
  chat: {
    emptyTitle: 'Chưa có tin nhắn',
    emptyDesc: 'Nhấn giữ nút micro và nói để bắt đầu hội thoại',
    sourceCorpus: 'Dịch từ kho thuật ngữ',
    sourceAuto: 'Dịch tự động',
    playSpeech: 'Nghe phát âm',
    pinToBroadcast: 'Ghim vào Phát loa',
  },
  contextBar: {
    active: 'Ngữ cảnh',
    singleMode: 'Dịch câu đơn',
    newSession: 'Phiên mới',
    divider: 'Bắt đầu phiên hội thoại mới',
    toggleTitle: 'Bật hoặc tắt trí nhớ ngữ cảnh 4 câu gần nhất',
    newSessionTitle: 'Xóa trí nhớ ngữ cảnh AI khi chuyển sang tiếp người dân mới',
  },
  quickPhrases: [
    {
        "vi": "Xin chào, tôi có thể giúp gì cho bạn?",
        "hmong": "Nhox zôngx, cur puôz paz tâu đaz tsi râu cox?",
        "audioId": "vits_qp_001"
    },
    {
        "vi": "Chào bà con, chúng tôi là Công an xã Nguyễn Huệ.",
        "hmong": "Nhox zôngx pêx xênhv, pêz zos Công an xã Nguyễn Huệ.",
        "audioId": "vits_qp_002"
    },
    {
        "vi": "Chào anh/chị, mời ngồi uống nước.",
        "hmong": "Nhox zôngx, thov cawz zaum hâuk đêx.",
        "audioId": "vits_qp_003"
    },
    {
        "vi": "Cảm ơn bà con đã hợp tác cùng Công an.",
        "hmong": "Uô tsâuk pêx xênhv tưz đros công an uô cê.",
        "audioId": "vits_qp_004"
    },
    {
        "vi": "Bạn vui lòng cung cấp thông tin cá nhân.",
        "hmong": "Thov cox muôx thông tin cá nhân trâu pêz saiz.",
        "audioId": "vits_qp_005"
    },
    {
        "vi": "Bạn đang sinh sống tại thôn nào?",
        "hmong": "Cox đaz nhox trâu luz jêx jok tưs?",
        "audioId": "vits_qp_006"
    },
    {
        "vi": "Bạn họ tên là gì, bao nhiêu tuổi?",
        "hmong": "Cox npe hu li chak, muôx pêx tsăngx xnôngz?",
        "audioId": "vits_qp_007"
    },
    {
        "vi": "Gia đình bạn có bao nhiêu người?",
        "hmong": "Cox tsêr muôx pêx tsăngx lênhx nênhs?",
        "audioId": "vits_qp_008"
    }
],
  quickPhraseCategories: [
    {
        "id": "chao_hoi",
        "label": "Chào hỏi & Tiếp dân",
        "phrases": [
            {
                "id": "qp_001",
                "vi": "Xin chào, tôi có thể giúp gì cho bạn?",
                "hmong": "Nhox zôngx, cur puôz paz tâu đaz tsi râu cox?",
                "phonetic": "nhò dôông, cư puô pá tâu đà chì rau cọ"
            },
            {
                "id": "qp_002",
                "vi": "Chào bà con, chúng tôi là Công an xã Nguyễn Huệ.",
                "hmong": "Nhox zôngx pêx xênhv, pêz zos Công an xã Nguyễn Huệ.",
                "phonetic": "nhò dôông pê xệnh, pế dò Công an xã Nguyễn Huệ"
            },
            {
                "id": "qp_003",
                "vi": "Chào anh/chị, mời ngồi uống nước.",
                "hmong": "Nhox zôngx, thov cawz zaum hâuk đêx.",
                "phonetic": "nhò dôông, thò càu dâum hâu đế"
            },
            {
                "id": "qp_004",
                "vi": "Cảm ơn bà con đã hợp tác cùng Công an.",
                "hmong": "Uô tsâuk pêx xênhv tưz đros công an uô cê.",
                "phonetic": "uô trau pê xệnh tứ đros công an uô cê"
            }
        ]
    },
    {
        "id": "thong_tin",
        "label": "Hỏi thông tin công dân",
        "phrases": [
            {
                "id": "qp_005",
                "vi": "Bạn vui lòng cung cấp thông tin cá nhân.",
                "hmong": "Thov cox muôx thông tin cá nhân trâu pêz saiz.",
                "phonetic": "thò cọ muô thông tin cá nhân rau pế xài"
            },
            {
                "id": "qp_006",
                "vi": "Bạn đang sinh sống tại thôn nào?",
                "hmong": "Cox đaz nhox trâu luz jêx jok tưs?",
                "phonetic": "cọ đa nhò rau lù dế dọ tư"
            },
            {
                "id": "qp_007",
                "vi": "Bạn họ tên là gì, bao nhiêu tuổi?",
                "hmong": "Cox npe hu li chak, muôx pêx tsăngx xnôngz?",
                "phonetic": "cọ mpe hu li tsam, muô pê trăng xnôông"
            },
            {
                "id": "qp_008",
                "vi": "Gia đình bạn có bao nhiêu người?",
                "hmong": "Cox tsêr muôx pêx tsăngx lênhx nênhs?",
                "phonetic": "cọ trê muô pê trăng lềnh nềnh"
            },
            {
                "id": "qp_009",
                "vi": "Bạn làm nghề gì ở đây?",
                "hmong": "Cox uô hâux lưv đaz tsi nhoz no?",
                "phonetic": "cọ uô hẩu lừ đà chì nhò no"
            }
        ]
    },
    {
        "id": "giay_to",
        "label": "Căn cước & VNeID",
        "phrases": [
            {
                "id": "qp_010",
                "vi": "Cho chúng tôi xem Căn cước công dân.",
                "hmong": "Thov cox muôx thẻ căn cước râu pêz saiz đuz.",
                "phonetic": "thò cọ muô thẻ căn cước rau pế xài đù"
            },
            {
                "id": "qp_011",
                "vi": "Bác đã cài ứng dụng VNeID trên điện thoại chưa?",
                "hmong": "Zơưs tưz nruab ứng dụng VNeID hauv xov tông tâu?",
                "phonetic": "dớ tứ nrua ứng dụng VNeID hảu xố tông tâu"
            },
            {
                "id": "qp_012",
                "vi": "Bạn đã làm CCCD gắn chip chưa?",
                "hmong": "Cox tưz uô thẻ căn cước muôx chip tâu?",
                "phonetic": "cọ tứ uô thẻ căn cước muô chíp tâu"
            },
            {
                "id": "qp_013",
                "vi": "Bà con xuất trình giấy đăng ký xe.",
                "hmong": "Pêx xênhv muôx giấy đăng ký xe râu pêz saiz.",
                "phonetic": "pê xệnh muô giấy đăng ký xe rau pế xài"
            },
            {
                "id": "qp_014",
                "vi": "Cho kiểm tra giấy tờ tùy thân.",
                "hmong": "Thov kiểm tra thẻ căn cước thiêz giấy tờ.",
                "phonetic": "thò kiểm tra thẻ căn cước thiê giấy tờ"
            }
        ]
    },
    {
        "id": "tam_tru",
        "label": "Tạm trú & Cư trú",
        "phrases": [
            {
                "id": "qp_015",
                "vi": "Bạn đến đây đăng ký tạm trú phải không?",
                "hmong": "Cox tuôx no sau npe nhox trơưr qang puôz zos?",
                "phonetic": "cọ tuô no xao mpe nhò trơư cang puô dò"
            },
            {
                "id": "qp_016",
                "vi": "Bạn dự định ở đây bao lâu?",
                "hmong": "Cox npaz siêz zuôr nhoz no ntêr pêx tsăngx?",
                "phonetic": "cọ mpa siê duô nhò no mđê pê trăng"
            },
            {
                "id": "qp_017",
                "vi": "Ai là chủ nhà trọ/chủ hộ bạn đang ở?",
                "hmong": "Tus tswv tsêr cox đaz nhoz zos lênhx tưs?",
                "phonetic": "tú trừ trê cọ đa nhò dò lềnh tư"
            },
            {
                "id": "qp_018",
                "vi": "Có người lạ đến lưu trú cần báo ngay.",
                "hmong": "Muôx nênhs lơưv tuôx nhoz tsuv pâu trâu công an tsik lơưv.",
                "phonetic": "muô nềnh lờ tuô nhò trũ pâu rau công an trì lờ"
            }
        ]
    },
    {
        "id": "an_ninh",
        "label": "Giao nộp vũ khí & An ninh",
        "phrases": [
            {
                "id": "qp_019",
                "vi": "Giao nộp súng kíp cho Công an xã.",
                "hmong": "Muôx phom kws tuôx nộp râu công an xã.",
                "phonetic": "muô phom cừ tuô nộp rau công an xã"
            },
            {
                "id": "qp_020",
                "vi": "Không nghe theo kẻ xấu xúi giục.",
                "hmong": "Tsik trâus mloog nênhs phêx ntxias.",
                "phonetic": "trì trầu mloong nềnh phề chìa"
            },
            {
                "id": "qp_021",
                "vi": "Không tàng trữ, buôn bán pháo nổ.",
                "hmong": "Tsik trâus chox thiêz muôz pháo nổ.",
                "phonetic": "trì trầu tró thiê muô pháo nổ"
            },
            {
                "id": "qp_022",
                "vi": "Cảnh giác với các thủ đoạn lừa đảo qua mạng.",
                "hmong": "Cev faz nênhs dag ntxias sâuv mạng xov tông.",
                "phonetic": "cọ fá nềnh đạ chìa sẩu mạng xố tông"
            }
        ]
    },
    {
        "id": "huong_dan",
        "label": "Hướng dẫn & Hoàn tất",
        "phrases": [
            {
                "id": "qp_023",
                "vi": "Bà con đi lại trên đường đèo sạt lở cẩn thận.",
                "hmong": "Pêx xênhv muk cêr roob nqêx ar sạt lở tsuv cev faz.",
                "phonetic": "pê xệnh mù cê rông nqè ạ sạt lở trũ cọ fá"
            },
            {
                "id": "qp_024",
                "vi": "Có việc cần giúp hãy báo ngay cho Công an xã.",
                "hmong": "Muôx hâux lưv đaz tsi tsuv pâu trâu công an xã tsik lơưv.",
                "phonetic": "muô hẩu lừ đà chì trũ pâu rau công an xã trì lờ"
            },
            {
                "id": "qp_025",
                "vi": "Điền thông tin vào mẫu đơn này.",
                "hmong": "Sau thông tin trâu mẫu đơn no.",
                "phonetic": "xao thông tin rau mẫu đơn no"
            },
            {
                "id": "qp_026",
                "vi": "Thủ tục đã xong, bà con có thể về.",
                "hmong": "Hâux lưv uô tas lơưv, pêx xênhv muk lo lơưv.",
                "phonetic": "hẩu lừ uô tag lờ, pê xệnh mù lo lờ"
            }
        ]
    }
],
  recording: {
    idle: 'Nhấn giữ để nói',
    recording: 'Đang nghe… thả tay để dịch',
    processing: 'Đang dịch…',
    error: 'Không nghe rõ, vui lòng nói lại',
    tapFallback: 'Hoặc chạm để bật/tắt ghi âm',
  },
  dictionary: {
    bannerDesc: 'Tra cứu nhanh thuật ngữ nghiệp vụ và mẫu câu giao tiếp Việt – Mông.',
    tabVocab: 'Tra cứu nghiệp vụ',
    tabTones: 'Bảng thanh điệu Chữ Mông Việt Nam',
    searchPlaceholder: 'Tìm kiếm tiếng Việt hoặc tiếng Mông...',
    voiceSearchTitle: 'Tìm kiếm bằng giọng nói',
    allCategories: 'Tất cả',
    needsReviewTag: 'Chờ kiểm duyệt',
    emptyTitle: 'Không tìm thấy trong kho thuật ngữ',
    emptyNote: 'Hệ thống chỉ hiển thị thuật ngữ đã được kiểm duyệt.',
    pinToBroadcast: 'Ghim vào Phát loa',
    categories: {
      all: 'Tất cả',
      giay_to: 'Giấy tờ',
      cu_tru: 'Cư trú',
      ma_tuy: 'Ma túy',
      xuat_nhap_canh: 'Xuất nhập cảnh',
      phap_luat: 'Pháp luật',
    },
  },
  broadcast: {
    cardTitle: 'Câu đang phát',
    changeSentenceBtn: 'Đổi câu',
    emptySentence: 'Chưa chọn câu phát loa. Hãy bấm "Đổi câu" hoặc ghim từ Hội thoại / Từ điển.',
    unverifiedWarning: 'Câu này chưa có bản dịch tiếng Mông được kiểm duyệt. Không thể phát âm thanh.',
    repeatLabel: 'Số lần lặp',
    repeatInfinite: 'Liên tục',
    intervalLabel: 'Khoảng nghỉ giữa các lần',
    rateNote: (rate) => `Tốc độ đọc hiện tại: ${rate}x`,
    rateLink: 'Chỉnh trong Cài đặt',
    btnPlay: 'BẮT ĐẦU PHÁT LOA',
    btnStop: 'DỪNG PHÁT',
    statusPlaying: (curr, total) => `Đang phát lần ${curr} / ${total}`,
    statusPlayingInfinite: (curr) => `Đang phát liên tục (Lần ${curr})`,
    statusWaiting: (sec) => `Nghỉ ${sec}s trước lần tiếp theo...`,
    timeoutNotice: 'Chế độ liên tục sẽ tự động dừng sau 30 phút để bảo vệ thiết bị.',
    volumeReminder: 'Tăng âm lượng máy lên tối đa để phát rõ ngoài trời.',
    fullScreenBtn: 'Chế độ toàn màn hình',
    exitFullScreen: 'Thoát toàn màn hình',
    historyTitle: 'Lịch sử phát gần đây',
    emptyHistory: 'Chưa có lịch sử phát loa.',
    clearHistoryBtn: 'Xóa lịch sử phát',
    sheetTitle: 'Chọn câu để phát loa',
    sheetSourcePreset: 'Câu mẫu tuyên truyền',
    sheetSourceChat: 'Từ lịch sử hội thoại',
    sheetSourceDict: 'Từ điển song ngữ',
  },
  miniPlayer: {
    playingTitle: 'Đang phát loa:',
    stopBtn: 'DỪNG',
  },
  settings: {
    groupSpeech: 'Giọng đọc & Tốc độ',
    speechRateLabel: 'Tốc độ giọng đọc',
    testSpeechBtn: 'Nghe thử mẫu',
    testSpeechSample: 'Xin chào bà con nhân dân trong xóm bản.',
    groupFont: 'Cỡ chữ hiển thị',
    fontSm: 'Nhỏ',
    fontMd: 'Vừa',
    fontLg: 'Lớn',
    fontXl: 'Rất lớn',
    previewTitle: 'Xem trước cỡ chữ',
    previewBubbleOriginal: 'Chào bà con, chúng tôi là Công an xã Nguyễn Huệ.',
    previewBubbleTranslation: 'Nhox zôngx pêx xênhv, pêz zos công an xã Nguyễn Huệ.',
    previewDictVi: 'Căn cước công dân',
    previewDictHmong: 'Thẻ căn cước / Ntơưr tuz khej',
    groupDisplay: 'Hiển thị & Nguồn điện',
    highContrastLabel: 'Chế độ tương phản cao',
    highContrastDesc: 'Nền trắng thuần, chữ đen tuyền, tăng độ rõ nét dưới trời nắng gắt.',
    wakeLockLabel: 'Giữ màn hình luôn sáng khi phát loa',
    wakeLockDesc: 'Ngăn máy tắt màn hình khi đang phát thông báo lặp lại.',
    groupBehavior: 'Thao tác & Phản hồi',
    hapticsLabel: 'Rung phản hồi khi bấm micro',
    hapticsDesc: 'Tạo cảm giác bấm nút vật lý khi thao tác một tay.',
    groupData: 'Dữ liệu thiết bị',
    clearChatBtn: 'Xóa lịch sử hội thoại',
    clearBroadcastBtn: 'Xóa lịch sử phát loa',
    resetSettingsBtn: 'Khôi phục cài đặt mặc định',
    groupAbout: 'Giới thiệu ứng dụng',
    aboutApp: 'Lời Bản — Trợ Lý AI Phiên Dịch Tiếng Mông',
    aboutVersion: 'Phiên bản v0.1 (Nguyên mẫu Ngoại tuyến)',
    aboutOfflineNote: 'Dữ liệu chỉ lưu trên thiết bị. Không đồng bộ lên máy chủ.',
  },
  modal: {
    clearTitle: 'Xác nhận xóa hội thoại',
    clearDesc: 'Toàn bộ nội dung đàm thoại trên thiết bị sẽ bị xóa vĩnh viễn và không thể khôi phục.',
    clearBroadcastTitle: 'Xác nhận xóa lịch sử phát loa',
    clearBroadcastDesc: 'Toàn bộ danh sách ghi nhận phát loa trên thiết bị sẽ bị xóa.',
    resetSettingsTitle: 'Khôi phục cài đặt mặc định',
    resetSettingsDesc: 'Tất cả cỡ chữ, tốc độ đọc và tùy chọn hiển thị sẽ trở về mặc định ban đầu.',
    cancel: 'Hủy',
    confirmClear: 'Xóa ngay',
    confirmReset: 'Khôi phục',
  },
};
