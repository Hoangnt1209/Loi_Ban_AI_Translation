(() => {
  var __getOwnPropNames = Object.getOwnPropertyNames;
  var __esm = (fn, res, err) => function __init() {
    if (err) throw err[0];
    try {
      return fn && (res = (0, fn[__getOwnPropNames(fn)[0]])(fn = 0)), res;
    } catch (e) {
      throw err = [e], e;
    }
  };
  var __commonJS = (cb, mod) => function __require() {
    try {
      return mod || (0, cb[__getOwnPropNames(cb)[0]])((mod = { exports: {} }).exports, mod), mod.exports;
    } catch (e) {
      throw mod = 0, e;
    }
  };

  // js/strings.js
  var STRINGS;
  var init_strings = __esm({
    "js/strings.js"() {
      STRINGS = {
        appTitle: "L\u1EDDi B\u1EA3n",
        appSubtitle: "Phi\xEAn d\u1ECBch ti\u1EBFng M\xF4ng x\xE3 Nguy\u1EC5n Hu\u1EC7",
        appVersion: "Phi\xEAn b\u1EA3n v0.1 (Ngo\u1EA1i tuy\u1EBFn)",
        app: {
          name: "L\u1EDDi B\u1EA3n",
          title: "L\u1EDDi B\u1EA3n",
          subtitle: "Phi\xEAn d\u1ECBch ti\u1EBFng M\xF4ng x\xE3 Nguy\u1EC5n Hu\u1EC7",
          version: "v0.1"
        },
        tabs: {
          chat: "H\u1ED9i tho\u1EA1i",
          dictionary: "T\u1EEB \u0111i\u1EC3n",
          broadcast: "Ph\xE1t loa",
          settings: "C\xE0i \u0111\u1EB7t"
        },
        direction: {
          police: "C\xF4ng an x\xE3",
          villager: "B\xE0 con nh\xE2n d\xE2n",
          policeGreeting: "Ch\xE0o b\xE0 con, ch\xFAng t\xF4i l\xE0 C\xF4ng an x\xE3 Nguy\u1EC5n Hu\u1EC7.",
          viToHmong: "Vi\u1EC7t \u2192 M\xF4ng",
          hmongToVi: "M\xF4ng \u2192 Vi\u1EC7t",
          listeningOfficer: "\u0110ang l\u1EAFng nghe C\xE1n b\u1ED9...",
          listeningVillager: "\u0110ang l\u1EAFng nghe B\xE0 con...",
          roleOfficer: "C\xE1n b\u1ED9 C\xF4ng an",
          roleVillager: "Ng\u01B0\u1EDDi d\xE2n"
        },
        roles: {
          police: "C\xF4ng an x\xE3",
          villager: "B\xE0 con nh\xE2n d\xE2n",
          policeGreeting: "Ch\xE0o b\xE0 con, ch\xFAng t\xF4i l\xE0 C\xF4ng an x\xE3 Nguy\u1EC5n Hu\u1EC7.",
          viToHmong: "Vi\u1EC7t \u2192 M\xF4ng",
          hmongToVi: "M\xF4ng \u2192 Vi\u1EC7t",
          listeningOfficer: "\u0110ang l\u1EAFng nghe C\xE1n b\u1ED9...",
          listeningVillager: "\u0110ang l\u1EAFng nghe B\xE0 con...",
          roleOfficer: "C\xE1n b\u1ED9 C\xF4ng an",
          roleVillager: "Ng\u01B0\u1EDDi d\xE2n"
        },
        chat: {
          emptyTitle: "Ch\u01B0a c\xF3 tin nh\u1EAFn",
          emptyDesc: "Nh\u1EA5n gi\u1EEF n\xFAt micro v\xE0 n\xF3i \u0111\u1EC3 b\u1EAFt \u0111\u1EA7u h\u1ED9i tho\u1EA1i",
          sourceCorpus: "D\u1ECBch t\u1EEB kho thu\u1EADt ng\u1EEF",
          sourceAuto: "D\u1ECBch t\u1EF1 \u0111\u1ED9ng",
          playSpeech: "Nghe ph\xE1t \xE2m",
          pinToBroadcast: "Ghim v\xE0o Ph\xE1t loa"
        },
        quickPhrases: [
          {
            "vi": "Xin ch\xE0o, t\xF4i c\xF3 th\u1EC3 gi\xFAp g\xEC cho b\u1EA1n?",
            "hmong": "Nhox z\xF4ngx, cur pu\xF4z paz t\xE2u \u0111az tsi r\xE2u cox?",
            "audioId": "vits_qp_001"
          },
          {
            "vi": "Ch\xE0o b\xE0 con, ch\xFAng t\xF4i l\xE0 C\xF4ng an x\xE3 Nguy\u1EC5n Hu\u1EC7.",
            "hmong": "Nhox z\xF4ngx p\xEAx x\xEAnhv, p\xEAz zos C\xF4ng an x\xE3 Nguy\u1EC5n Hu\u1EC7.",
            "audioId": "vits_qp_002"
          },
          {
            "vi": "Ch\xE0o anh/ch\u1ECB, m\u1EDDi ng\u1ED3i u\u1ED1ng n\u01B0\u1EDBc.",
            "hmong": "Nhox z\xF4ngx, thov cawz zaum h\xE2uk \u0111\xEAx.",
            "audioId": "vits_qp_003"
          },
          {
            "vi": "C\u1EA3m \u01A1n b\xE0 con \u0111\xE3 h\u1EE3p t\xE1c c\xF9ng C\xF4ng an.",
            "hmong": "U\xF4 ts\xE2uk p\xEAx x\xEAnhv t\u01B0z \u0111ros c\xF4ng an u\xF4 c\xEA.",
            "audioId": "vits_qp_004"
          },
          {
            "vi": "B\u1EA1n vui l\xF2ng cung c\u1EA5p th\xF4ng tin c\xE1 nh\xE2n.",
            "hmong": "Thov cox mu\xF4x th\xF4ng tin c\xE1 nh\xE2n tr\xE2u p\xEAz saiz.",
            "audioId": "vits_qp_005"
          },
          {
            "vi": "B\u1EA1n \u0111ang sinh s\u1ED1ng t\u1EA1i th\xF4n n\xE0o?",
            "hmong": "Cox \u0111az nhox tr\xE2u luz j\xEAx jok t\u01B0s?",
            "audioId": "vits_qp_006"
          },
          {
            "vi": "B\u1EA1n h\u1ECD t\xEAn l\xE0 g\xEC, bao nhi\xEAu tu\u1ED5i?",
            "hmong": "Cox npe hu li chak, mu\xF4x p\xEAx ts\u0103ngx xn\xF4ngz?",
            "audioId": "vits_qp_007"
          },
          {
            "vi": "Gia \u0111\xECnh b\u1EA1n c\xF3 bao nhi\xEAu ng\u01B0\u1EDDi?",
            "hmong": "Cox ts\xEAr mu\xF4x p\xEAx ts\u0103ngx l\xEAnhx n\xEAnhs?",
            "audioId": "vits_qp_008"
          }
        ],
        quickPhraseCategories: [
          {
            "id": "chao_hoi",
            "label": "Ch\xE0o h\u1ECFi & Ti\u1EBFp d\xE2n",
            "phrases": [
              {
                "id": "qp_001",
                "vi": "Xin ch\xE0o, t\xF4i c\xF3 th\u1EC3 gi\xFAp g\xEC cho b\u1EA1n?",
                "hmong": "Nhox z\xF4ngx, cur pu\xF4z paz t\xE2u \u0111az tsi r\xE2u cox?",
                "phonetic": "nh\xF2 d\xF4\xF4ng, c\u01B0 pu\xF4 p\xE1 t\xE2u \u0111\xE0 ch\xEC rau c\u1ECD"
              },
              {
                "id": "qp_002",
                "vi": "Ch\xE0o b\xE0 con, ch\xFAng t\xF4i l\xE0 C\xF4ng an x\xE3 Nguy\u1EC5n Hu\u1EC7.",
                "hmong": "Nhox z\xF4ngx p\xEAx x\xEAnhv, p\xEAz zos C\xF4ng an x\xE3 Nguy\u1EC5n Hu\u1EC7.",
                "phonetic": "nh\xF2 d\xF4\xF4ng p\xEA x\u1EC7nh, p\u1EBF d\xF2 C\xF4ng an x\xE3 Nguy\u1EC5n Hu\u1EC7"
              },
              {
                "id": "qp_003",
                "vi": "Ch\xE0o anh/ch\u1ECB, m\u1EDDi ng\u1ED3i u\u1ED1ng n\u01B0\u1EDBc.",
                "hmong": "Nhox z\xF4ngx, thov cawz zaum h\xE2uk \u0111\xEAx.",
                "phonetic": "nh\xF2 d\xF4\xF4ng, th\xF2 c\xE0u d\xE2um h\xE2u \u0111\u1EBF"
              },
              {
                "id": "qp_004",
                "vi": "C\u1EA3m \u01A1n b\xE0 con \u0111\xE3 h\u1EE3p t\xE1c c\xF9ng C\xF4ng an.",
                "hmong": "U\xF4 ts\xE2uk p\xEAx x\xEAnhv t\u01B0z \u0111ros c\xF4ng an u\xF4 c\xEA.",
                "phonetic": "u\xF4 trau p\xEA x\u1EC7nh t\u1EE9 \u0111ros c\xF4ng an u\xF4 c\xEA"
              }
            ]
          },
          {
            "id": "thong_tin",
            "label": "H\u1ECFi th\xF4ng tin c\xF4ng d\xE2n",
            "phrases": [
              {
                "id": "qp_005",
                "vi": "B\u1EA1n vui l\xF2ng cung c\u1EA5p th\xF4ng tin c\xE1 nh\xE2n.",
                "hmong": "Thov cox mu\xF4x th\xF4ng tin c\xE1 nh\xE2n tr\xE2u p\xEAz saiz.",
                "phonetic": "th\xF2 c\u1ECD mu\xF4 th\xF4ng tin c\xE1 nh\xE2n rau p\u1EBF x\xE0i"
              },
              {
                "id": "qp_006",
                "vi": "B\u1EA1n \u0111ang sinh s\u1ED1ng t\u1EA1i th\xF4n n\xE0o?",
                "hmong": "Cox \u0111az nhox tr\xE2u luz j\xEAx jok t\u01B0s?",
                "phonetic": "c\u1ECD \u0111a nh\xF2 rau l\xF9 d\u1EBF d\u1ECD t\u01B0"
              },
              {
                "id": "qp_007",
                "vi": "B\u1EA1n h\u1ECD t\xEAn l\xE0 g\xEC, bao nhi\xEAu tu\u1ED5i?",
                "hmong": "Cox npe hu li chak, mu\xF4x p\xEAx ts\u0103ngx xn\xF4ngz?",
                "phonetic": "c\u1ECD mpe hu li tsam, mu\xF4 p\xEA tr\u0103ng xn\xF4\xF4ng"
              },
              {
                "id": "qp_008",
                "vi": "Gia \u0111\xECnh b\u1EA1n c\xF3 bao nhi\xEAu ng\u01B0\u1EDDi?",
                "hmong": "Cox ts\xEAr mu\xF4x p\xEAx ts\u0103ngx l\xEAnhx n\xEAnhs?",
                "phonetic": "c\u1ECD tr\xEA mu\xF4 p\xEA tr\u0103ng l\u1EC1nh n\u1EC1nh"
              },
              {
                "id": "qp_009",
                "vi": "B\u1EA1n l\xE0m ngh\u1EC1 g\xEC \u1EDF \u0111\xE2y?",
                "hmong": "Cox u\xF4 h\xE2ux l\u01B0v \u0111az tsi nhoz no?",
                "phonetic": "c\u1ECD u\xF4 h\u1EA9u l\u1EEB \u0111\xE0 ch\xEC nh\xF2 no"
              }
            ]
          },
          {
            "id": "giay_to",
            "label": "C\u0103n c\u01B0\u1EDBc & VNeID",
            "phrases": [
              {
                "id": "qp_010",
                "vi": "Cho ch\xFAng t\xF4i xem C\u0103n c\u01B0\u1EDBc c\xF4ng d\xE2n.",
                "hmong": "Thov cox mu\xF4x th\u1EBB c\u0103n c\u01B0\u1EDBc r\xE2u p\xEAz saiz \u0111uz.",
                "phonetic": "th\xF2 c\u1ECD mu\xF4 th\u1EBB c\u0103n c\u01B0\u1EDBc rau p\u1EBF x\xE0i \u0111\xF9"
              },
              {
                "id": "qp_011",
                "vi": "B\xE1c \u0111\xE3 c\xE0i \u1EE9ng d\u1EE5ng VNeID tr\xEAn \u0111i\u1EC7n tho\u1EA1i ch\u01B0a?",
                "hmong": "Z\u01A1\u01B0s t\u01B0z nruab \u1EE9ng d\u1EE5ng VNeID hauv xov t\xF4ng t\xE2u?",
                "phonetic": "d\u1EDB t\u1EE9 nrua \u1EE9ng d\u1EE5ng VNeID h\u1EA3u x\u1ED1 t\xF4ng t\xE2u"
              },
              {
                "id": "qp_012",
                "vi": "B\u1EA1n \u0111\xE3 l\xE0m CCCD g\u1EAFn chip ch\u01B0a?",
                "hmong": "Cox t\u01B0z u\xF4 th\u1EBB c\u0103n c\u01B0\u1EDBc mu\xF4x chip t\xE2u?",
                "phonetic": "c\u1ECD t\u1EE9 u\xF4 th\u1EBB c\u0103n c\u01B0\u1EDBc mu\xF4 ch\xEDp t\xE2u"
              },
              {
                "id": "qp_013",
                "vi": "B\xE0 con xu\u1EA5t tr\xECnh gi\u1EA5y \u0111\u0103ng k\xFD xe.",
                "hmong": "P\xEAx x\xEAnhv mu\xF4x gi\u1EA5y \u0111\u0103ng k\xFD xe r\xE2u p\xEAz saiz.",
                "phonetic": "p\xEA x\u1EC7nh mu\xF4 gi\u1EA5y \u0111\u0103ng k\xFD xe rau p\u1EBF x\xE0i"
              },
              {
                "id": "qp_014",
                "vi": "Cho ki\u1EC3m tra gi\u1EA5y t\u1EDD t\xF9y th\xE2n.",
                "hmong": "Thov ki\u1EC3m tra th\u1EBB c\u0103n c\u01B0\u1EDBc thi\xEAz gi\u1EA5y t\u1EDD.",
                "phonetic": "th\xF2 ki\u1EC3m tra th\u1EBB c\u0103n c\u01B0\u1EDBc thi\xEA gi\u1EA5y t\u1EDD"
              }
            ]
          },
          {
            "id": "tam_tru",
            "label": "T\u1EA1m tr\xFA & C\u01B0 tr\xFA",
            "phrases": [
              {
                "id": "qp_015",
                "vi": "B\u1EA1n \u0111\u1EBFn \u0111\xE2y \u0111\u0103ng k\xFD t\u1EA1m tr\xFA ph\u1EA3i kh\xF4ng?",
                "hmong": "Cox tu\xF4x no sau npe nhox tr\u01A1\u01B0r qang pu\xF4z zos?",
                "phonetic": "c\u1ECD tu\xF4 no xao mpe nh\xF2 tr\u01A1\u01B0 cang pu\xF4 d\xF2"
              },
              {
                "id": "qp_016",
                "vi": "B\u1EA1n d\u1EF1 \u0111\u1ECBnh \u1EDF \u0111\xE2y bao l\xE2u?",
                "hmong": "Cox npaz si\xEAz zu\xF4r nhoz no nt\xEAr p\xEAx ts\u0103ngx?",
                "phonetic": "c\u1ECD mpa si\xEA du\xF4 nh\xF2 no m\u0111\xEA p\xEA tr\u0103ng"
              },
              {
                "id": "qp_017",
                "vi": "Ai l\xE0 ch\u1EE7 nh\xE0 tr\u1ECD/ch\u1EE7 h\u1ED9 b\u1EA1n \u0111ang \u1EDF?",
                "hmong": "Tus tswv ts\xEAr cox \u0111az nhoz zos l\xEAnhx t\u01B0s?",
                "phonetic": "t\xFA tr\u1EEB tr\xEA c\u1ECD \u0111a nh\xF2 d\xF2 l\u1EC1nh t\u01B0"
              },
              {
                "id": "qp_018",
                "vi": "C\xF3 ng\u01B0\u1EDDi l\u1EA1 \u0111\u1EBFn l\u01B0u tr\xFA c\u1EA7n b\xE1o ngay.",
                "hmong": "Mu\xF4x n\xEAnhs l\u01A1\u01B0v tu\xF4x nhoz tsuv p\xE2u tr\xE2u c\xF4ng an tsik l\u01A1\u01B0v.",
                "phonetic": "mu\xF4 n\u1EC1nh l\u1EDD tu\xF4 nh\xF2 tr\u0169 p\xE2u rau c\xF4ng an tr\xEC l\u1EDD"
              }
            ]
          },
          {
            "id": "an_ninh",
            "label": "Giao n\u1ED9p v\u0169 kh\xED & An ninh",
            "phrases": [
              {
                "id": "qp_019",
                "vi": "Giao n\u1ED9p s\xFAng k\xEDp cho C\xF4ng an x\xE3.",
                "hmong": "Mu\xF4x phom kws tu\xF4x n\u1ED9p r\xE2u c\xF4ng an x\xE3.",
                "phonetic": "mu\xF4 phom c\u1EEB tu\xF4 n\u1ED9p rau c\xF4ng an x\xE3"
              },
              {
                "id": "qp_020",
                "vi": "Kh\xF4ng nghe theo k\u1EBB x\u1EA5u x\xFAi gi\u1EE5c.",
                "hmong": "Tsik tr\xE2us mloog n\xEAnhs ph\xEAx ntxias.",
                "phonetic": "tr\xEC tr\u1EA7u mloong n\u1EC1nh ph\u1EC1 ch\xECa"
              },
              {
                "id": "qp_021",
                "vi": "Kh\xF4ng t\xE0ng tr\u1EEF, bu\xF4n b\xE1n ph\xE1o n\u1ED5.",
                "hmong": "Tsik tr\xE2us chox thi\xEAz mu\xF4z ph\xE1o n\u1ED5.",
                "phonetic": "tr\xEC tr\u1EA7u tr\xF3 thi\xEA mu\xF4 ph\xE1o n\u1ED5"
              },
              {
                "id": "qp_022",
                "vi": "C\u1EA3nh gi\xE1c v\u1EDBi c\xE1c th\u1EE7 \u0111o\u1EA1n l\u1EEBa \u0111\u1EA3o qua m\u1EA1ng.",
                "hmong": "Cev faz n\xEAnhs dag ntxias s\xE2uv m\u1EA1ng xov t\xF4ng.",
                "phonetic": "c\u1ECD f\xE1 n\u1EC1nh \u0111\u1EA1 ch\xECa s\u1EA9u m\u1EA1ng x\u1ED1 t\xF4ng"
              }
            ]
          },
          {
            "id": "huong_dan",
            "label": "H\u01B0\u1EDBng d\u1EABn & Ho\xE0n t\u1EA5t",
            "phrases": [
              {
                "id": "qp_023",
                "vi": "B\xE0 con \u0111i l\u1EA1i tr\xEAn \u0111\u01B0\u1EDDng \u0111\xE8o s\u1EA1t l\u1EDF c\u1EA9n th\u1EADn.",
                "hmong": "P\xEAx x\xEAnhv muk c\xEAr roob nq\xEAx ar s\u1EA1t l\u1EDF tsuv cev faz.",
                "phonetic": "p\xEA x\u1EC7nh m\xF9 c\xEA r\xF4ng nq\xE8 \u1EA1 s\u1EA1t l\u1EDF tr\u0169 c\u1ECD f\xE1"
              },
              {
                "id": "qp_024",
                "vi": "C\xF3 vi\u1EC7c c\u1EA7n gi\xFAp h\xE3y b\xE1o ngay cho C\xF4ng an x\xE3.",
                "hmong": "Mu\xF4x h\xE2ux l\u01B0v \u0111az tsi tsuv p\xE2u tr\xE2u c\xF4ng an x\xE3 tsik l\u01A1\u01B0v.",
                "phonetic": "mu\xF4 h\u1EA9u l\u1EEB \u0111\xE0 ch\xEC tr\u0169 p\xE2u rau c\xF4ng an x\xE3 tr\xEC l\u1EDD"
              },
              {
                "id": "qp_025",
                "vi": "\u0110i\u1EC1n th\xF4ng tin v\xE0o m\u1EABu \u0111\u01A1n n\xE0y.",
                "hmong": "Sau th\xF4ng tin tr\xE2u m\u1EABu \u0111\u01A1n no.",
                "phonetic": "xao th\xF4ng tin rau m\u1EABu \u0111\u01A1n no"
              },
              {
                "id": "qp_026",
                "vi": "Th\u1EE7 t\u1EE5c \u0111\xE3 xong, b\xE0 con c\xF3 th\u1EC3 v\u1EC1.",
                "hmong": "H\xE2ux l\u01B0v u\xF4 tas l\u01A1\u01B0v, p\xEAx x\xEAnhv muk lo l\u01A1\u01B0v.",
                "phonetic": "h\u1EA9u l\u1EEB u\xF4 tag l\u1EDD, p\xEA x\u1EC7nh m\xF9 lo l\u1EDD"
              }
            ]
          }
        ],
        recording: {
          idle: "Nh\u1EA5n gi\u1EEF \u0111\u1EC3 n\xF3i",
          recording: "\u0110ang nghe\u2026 th\u1EA3 tay \u0111\u1EC3 d\u1ECBch",
          processing: "\u0110ang d\u1ECBch\u2026",
          error: "Kh\xF4ng nghe r\xF5, vui l\xF2ng n\xF3i l\u1EA1i",
          tapFallback: "Ho\u1EB7c ch\u1EA1m \u0111\u1EC3 b\u1EADt/t\u1EAFt ghi \xE2m"
        },
        dictionary: {
          bannerDesc: "Tra c\u1EE9u nhanh thu\u1EADt ng\u1EEF nghi\u1EC7p v\u1EE5 v\xE0 m\u1EABu c\xE2u giao ti\u1EBFp Vi\u1EC7t \u2013 M\xF4ng.",
          tabVocab: "Tra c\u1EE9u nghi\u1EC7p v\u1EE5",
          tabTones: "B\u1EA3ng thanh \u0111i\u1EC7u RPA",
          searchPlaceholder: "T\xECm ki\u1EBFm ti\u1EBFng Vi\u1EC7t ho\u1EB7c ti\u1EBFng M\xF4ng...",
          voiceSearchTitle: "T\xECm ki\u1EBFm b\u1EB1ng gi\u1ECDng n\xF3i",
          allCategories: "T\u1EA5t c\u1EA3",
          needsReviewTag: "Ch\u1EDD ki\u1EC3m duy\u1EC7t",
          emptyTitle: "Kh\xF4ng t\xECm th\u1EA5y trong kho thu\u1EADt ng\u1EEF",
          emptyNote: "H\u1EC7 th\u1ED1ng ch\u1EC9 hi\u1EC3n th\u1ECB thu\u1EADt ng\u1EEF \u0111\xE3 \u0111\u01B0\u1EE3c ki\u1EC3m duy\u1EC7t.",
          pinToBroadcast: "Ghim v\xE0o Ph\xE1t loa",
          categories: {
            all: "T\u1EA5t c\u1EA3",
            giay_to: "Gi\u1EA5y t\u1EDD",
            cu_tru: "C\u01B0 tr\xFA",
            ma_tuy: "Ma t\xFAy",
            xuat_nhap_canh: "Xu\u1EA5t nh\u1EADp c\u1EA3nh",
            phap_luat: "Ph\xE1p lu\u1EADt"
          }
        },
        broadcast: {
          cardTitle: "C\xE2u \u0111ang ph\xE1t",
          changeSentenceBtn: "\u0110\u1ED5i c\xE2u",
          emptySentence: 'Ch\u01B0a ch\u1ECDn c\xE2u ph\xE1t loa. H\xE3y b\u1EA5m "\u0110\u1ED5i c\xE2u" ho\u1EB7c ghim t\u1EEB H\u1ED9i tho\u1EA1i / T\u1EEB \u0111i\u1EC3n.',
          unverifiedWarning: "C\xE2u n\xE0y ch\u01B0a c\xF3 b\u1EA3n d\u1ECBch ti\u1EBFng M\xF4ng \u0111\u01B0\u1EE3c ki\u1EC3m duy\u1EC7t. Kh\xF4ng th\u1EC3 ph\xE1t \xE2m thanh.",
          repeatLabel: "S\u1ED1 l\u1EA7n l\u1EB7p",
          repeatInfinite: "Li\xEAn t\u1EE5c",
          intervalLabel: "Kho\u1EA3ng ngh\u1EC9 gi\u1EEFa c\xE1c l\u1EA7n",
          rateNote: (rate) => `T\u1ED1c \u0111\u1ED9 \u0111\u1ECDc hi\u1EC7n t\u1EA1i: ${rate}x`,
          rateLink: "Ch\u1EC9nh trong C\xE0i \u0111\u1EB7t",
          btnPlay: "B\u1EAET \u0110\u1EA6U PH\xC1T LOA",
          btnStop: "D\u1EEANG PH\xC1T",
          statusPlaying: (curr, total) => `\u0110ang ph\xE1t l\u1EA7n ${curr} / ${total}`,
          statusPlayingInfinite: (curr) => `\u0110ang ph\xE1t li\xEAn t\u1EE5c (L\u1EA7n ${curr})`,
          statusWaiting: (sec) => `Ngh\u1EC9 ${sec}s tr\u01B0\u1EDBc l\u1EA7n ti\u1EBFp theo...`,
          timeoutNotice: "Ch\u1EBF \u0111\u1ED9 li\xEAn t\u1EE5c s\u1EBD t\u1EF1 \u0111\u1ED9ng d\u1EEBng sau 30 ph\xFAt \u0111\u1EC3 b\u1EA3o v\u1EC7 thi\u1EBFt b\u1ECB.",
          volumeReminder: "T\u0103ng \xE2m l\u01B0\u1EE3ng m\xE1y l\xEAn t\u1ED1i \u0111a \u0111\u1EC3 ph\xE1t r\xF5 ngo\xE0i tr\u1EDDi.",
          fullScreenBtn: "Ch\u1EBF \u0111\u1ED9 to\xE0n m\xE0n h\xECnh",
          exitFullScreen: "Tho\xE1t to\xE0n m\xE0n h\xECnh",
          historyTitle: "L\u1ECBch s\u1EED ph\xE1t g\u1EA7n \u0111\xE2y",
          emptyHistory: "Ch\u01B0a c\xF3 l\u1ECBch s\u1EED ph\xE1t loa.",
          clearHistoryBtn: "X\xF3a l\u1ECBch s\u1EED ph\xE1t",
          sheetTitle: "Ch\u1ECDn c\xE2u \u0111\u1EC3 ph\xE1t loa",
          sheetSourcePreset: "C\xE2u m\u1EABu tuy\xEAn truy\u1EC1n",
          sheetSourceChat: "T\u1EEB l\u1ECBch s\u1EED h\u1ED9i tho\u1EA1i",
          sheetSourceDict: "T\u1EEB \u0111i\u1EC3n song ng\u1EEF"
        },
        miniPlayer: {
          playingTitle: "\u0110ang ph\xE1t loa:",
          stopBtn: "D\u1EEANG"
        },
        settings: {
          groupSpeech: "Gi\u1ECDng \u0111\u1ECDc & T\u1ED1c \u0111\u1ED9",
          speechRateLabel: "T\u1ED1c \u0111\u1ED9 gi\u1ECDng \u0111\u1ECDc",
          testSpeechBtn: "Nghe th\u1EED m\u1EABu",
          testSpeechSample: "Xin ch\xE0o b\xE0 con nh\xE2n d\xE2n trong x\xF3m b\u1EA3n.",
          groupFont: "C\u1EE1 ch\u1EEF hi\u1EC3n th\u1ECB",
          fontSm: "Nh\u1ECF",
          fontMd: "V\u1EEBa",
          fontLg: "L\u1EDBn",
          fontXl: "R\u1EA5t l\u1EDBn",
          previewTitle: "Xem tr\u01B0\u1EDBc c\u1EE1 ch\u1EEF",
          previewBubbleOriginal: "Ch\xE0o b\xE0 con, ch\xFAng t\xF4i l\xE0 C\xF4ng an x\xE3 Nguy\u1EC5n Hu\u1EC7.",
          previewBubbleTranslation: "Nhox z\xF4ngx p\xEAx x\xEAnhv, p\xEAz zos c\xF4ng an x\xE3 Nguy\u1EC5n Hu\u1EC7.",
          previewDictVi: "C\u0103n c\u01B0\u1EDBc c\xF4ng d\xE2n",
          previewDictHmong: "Th\u1EBB c\u0103n c\u01B0\u1EDBc / Nt\u01A1\u01B0r tuz khej",
          groupDisplay: "Hi\u1EC3n th\u1ECB & Ngu\u1ED3n \u0111i\u1EC7n",
          highContrastLabel: "Ch\u1EBF \u0111\u1ED9 t\u01B0\u01A1ng ph\u1EA3n cao",
          highContrastDesc: "N\u1EC1n tr\u1EAFng thu\u1EA7n, ch\u1EEF \u0111en tuy\u1EC1n, t\u0103ng \u0111\u1ED9 r\xF5 n\xE9t d\u01B0\u1EDBi tr\u1EDDi n\u1EAFng g\u1EAFt.",
          wakeLockLabel: "Gi\u1EEF m\xE0n h\xECnh lu\xF4n s\xE1ng khi ph\xE1t loa",
          wakeLockDesc: "Ng\u0103n m\xE1y t\u1EAFt m\xE0n h\xECnh khi \u0111ang ph\xE1t th\xF4ng b\xE1o l\u1EB7p l\u1EA1i.",
          groupBehavior: "Thao t\xE1c & Ph\u1EA3n h\u1ED3i",
          hapticsLabel: "Rung ph\u1EA3n h\u1ED3i khi b\u1EA5m micro",
          hapticsDesc: "T\u1EA1o c\u1EA3m gi\xE1c b\u1EA5m n\xFAt v\u1EADt l\xFD khi thao t\xE1c m\u1ED9t tay.",
          groupData: "D\u1EEF li\u1EC7u thi\u1EBFt b\u1ECB",
          clearChatBtn: "X\xF3a l\u1ECBch s\u1EED h\u1ED9i tho\u1EA1i",
          clearBroadcastBtn: "X\xF3a l\u1ECBch s\u1EED ph\xE1t loa",
          resetSettingsBtn: "Kh\xF4i ph\u1EE5c c\xE0i \u0111\u1EB7t m\u1EB7c \u0111\u1ECBnh",
          groupAbout: "Gi\u1EDBi thi\u1EC7u \u1EE9ng d\u1EE5ng",
          aboutApp: "L\u1EDDi B\u1EA3n \u2014 Tr\u1EE3 L\xFD AI Phi\xEAn D\u1ECBch Ti\u1EBFng M\xF4ng",
          aboutVersion: "Phi\xEAn b\u1EA3n v0.1 (Nguy\xEAn m\u1EABu Ngo\u1EA1i tuy\u1EBFn)",
          aboutOfflineNote: "D\u1EEF li\u1EC7u ch\u1EC9 l\u01B0u tr\xEAn thi\u1EBFt b\u1ECB. Kh\xF4ng \u0111\u1ED3ng b\u1ED9 l\xEAn m\xE1y ch\u1EE7."
        },
        modal: {
          clearTitle: "X\xE1c nh\u1EADn x\xF3a h\u1ED9i tho\u1EA1i",
          clearDesc: "To\xE0n b\u1ED9 n\u1ED9i dung \u0111\xE0m tho\u1EA1i tr\xEAn thi\u1EBFt b\u1ECB s\u1EBD b\u1ECB x\xF3a v\u0129nh vi\u1EC5n v\xE0 kh\xF4ng th\u1EC3 kh\xF4i ph\u1EE5c.",
          clearBroadcastTitle: "X\xE1c nh\u1EADn x\xF3a l\u1ECBch s\u1EED ph\xE1t loa",
          clearBroadcastDesc: "To\xE0n b\u1ED9 danh s\xE1ch ghi nh\u1EADn ph\xE1t loa tr\xEAn thi\u1EBFt b\u1ECB s\u1EBD b\u1ECB x\xF3a.",
          resetSettingsTitle: "Kh\xF4i ph\u1EE5c c\xE0i \u0111\u1EB7t m\u1EB7c \u0111\u1ECBnh",
          resetSettingsDesc: "T\u1EA5t c\u1EA3 c\u1EE1 ch\u1EEF, t\u1ED1c \u0111\u1ED9 \u0111\u1ECDc v\xE0 t\xF9y ch\u1ECDn hi\u1EC3n th\u1ECB s\u1EBD tr\u1EDF v\u1EC1 m\u1EB7c \u0111\u1ECBnh ban \u0111\u1EA7u.",
          cancel: "H\u1EE7y",
          confirmClear: "X\xF3a ngay",
          confirmReset: "Kh\xF4i ph\u1EE5c"
        }
      };
    }
  });

  // js/services/settingsService.js
  var SETTINGS_KEY, FONT_SCALE_MAP, DEFAULT_SETTINGS, SettingsService, settingsService;
  var init_settingsService = __esm({
    "js/services/settingsService.js"() {
      SETTINGS_KEY = "monglink.settings.v1";
      FONT_SCALE_MAP = {
        sm: 0.9,
        md: 1,
        lg: 1.2,
        xl: 1.4
      };
      DEFAULT_SETTINGS = {
        speechRate: 0.85,
        fontScale: "md",
        highContrast: false,
        haptics: true,
        keepScreenOn: true
      };
      SettingsService = class {
        constructor() {
          this.settings = this.loadSettings();
          this.applySettingsToDOM(this.settings);
        }
        loadSettings() {
          try {
            const saved = localStorage.getItem(SETTINGS_KEY);
            if (saved) {
              const parsed = JSON.parse(saved);
              delete parsed.aiServerUrl;
              return { ...DEFAULT_SETTINGS, ...parsed };
            }
          } catch (e) {
            console.warn("Could not read settings from localStorage:", e);
          }
          return { ...DEFAULT_SETTINGS };
        }
        saveSettings(updates) {
          this.settings = { ...this.settings, ...updates };
          try {
            localStorage.setItem(SETTINGS_KEY, JSON.stringify(this.settings));
          } catch (e) {
            console.warn("Could not save settings to localStorage:", e);
          }
          this.applySettingsToDOM(this.settings);
          return this.settings;
        }
        resetDefaults() {
          this.settings = { ...DEFAULT_SETTINGS };
          try {
            localStorage.removeItem(SETTINGS_KEY);
          } catch (e) {
          }
          this.applySettingsToDOM(this.settings);
          return this.settings;
        }
        getSettings() {
          return this.settings;
        }
        applySettingsToDOM(settings) {
          const scale = FONT_SCALE_MAP[settings.fontScale] || 1;
          document.documentElement.style.setProperty("--font-scale", scale);
          if (settings.highContrast) {
            document.documentElement.setAttribute("data-theme", "contrast");
          } else {
            document.documentElement.removeAttribute("data-theme");
          }
        }
        getSpeechRateLabel(rate) {
          if (rate <= 0.7) return "Ch\u1EADm";
          if (rate <= 0.95) return "V\u1EEBa";
          return "Nhanh";
        }
      };
      settingsService = new SettingsService();
    }
  });

  // js/services/translatorService.js
  function playNativeAndWait(startPlayback) {
    return new Promise((resolve) => {
      const id = `monglink-speech-${Date.now()}-${++nativeSpeechSequence}`;
      let settled = false;
      const finish = (played) => {
        if (settled) return;
        settled = true;
        clearTimeout(timeoutId);
        window.removeEventListener("nativeSpeechFinished", onFinished);
        resolve(played);
      };
      const onFinished = (event) => {
        if (event.detail?.id === id) finish(true);
      };
      const timeoutId = setTimeout(() => finish(true), 12e4);
      window.addEventListener("nativeSpeechFinished", onFinished);
      try {
        if (startPlayback(id) === false) finish(false);
      } catch (err) {
        console.warn("[TTS] Native playback failed:", err);
        finish(false);
      }
    });
  }
  async function loadNativeAudioManifest() {
    if (nativeAudioManifest !== null) return nativeAudioManifest;
    if (manifestLoading) return manifestLoading;
    manifestLoading = (async () => {
      try {
        const jsonRes = await fetch("./audio/manifest.json");
        if (jsonRes.ok) {
          const rawList = await jsonRes.json();
          nativeAudioManifest = rawList.map((entry) => ({
            id: entry.id,
            text_vi: entry.vi || entry.text_vi || "",
            text_hmong: entry.hmong || entry.text_hmong || "",
            file: entry.filename || entry.file || "",
            duration: parseFloat(entry.duration) || 0
          }));
          console.log(`[TTS] Loaded native audio manifest (JSON): ${nativeAudioManifest.length} entries`);
          return nativeAudioManifest;
        }
      } catch (err) {
        console.warn("[TTS] JSON manifest fetch failed, falling back to CSV:", err);
      }
      try {
        const res = await fetch("./audio/manifest.csv");
        if (!res.ok) {
          console.warn("[TTS] manifest.csv not found, native audio pack not available");
          nativeAudioManifest = [];
          return nativeAudioManifest;
        }
        const text = await res.text();
        const lines = text.trim().split("\n");
        const entries = [];
        for (let i = 1; i < lines.length; i++) {
          const line = lines[i].trim().replace(/\r$/, "");
          if (!line) continue;
          const parts = line.match(/(?:^|,)("(?:[^"]|"")*"|[^,]*)/g)?.map((p) => p.replace(/^,/, "").replace(/^"(.*)"$/, "$1").replace(/""/g, '"')) || [];
          if (parts.length >= 4) {
            entries.push({
              id: parts[0],
              text_vi: parts[1],
              text_hmong: parts.length >= 5 ? parts[2] : "",
              file: parts.length >= 5 ? parts[3] : parts[2],
              duration: parseFloat(parts[parts.length - 1]) || 0
            });
          }
        }
        nativeAudioManifest = entries;
        console.log(`[TTS] Loaded native audio manifest (CSV): ${entries.length} entries`);
        return nativeAudioManifest;
      } catch (err) {
        console.warn("[TTS] Failed to load audio manifest:", err);
        nativeAudioManifest = [];
        return nativeAudioManifest;
      }
    })();
    return manifestLoading;
  }
  function normalizeForAudioMatch(str) {
    if (!str) return "";
    return str.toLowerCase().replace(/[.,!?;:"'()\[\]{}\/\\-]/g, " ").replace(/\s+/g, " ").trim();
  }
  function findNativeAudio(text, manifest) {
    if (!manifest || manifest.length === 0 || !text) return null;
    const clean = normalizeForAudioMatch(text);
    if (!clean) return null;
    for (const entry of manifest) {
      const hmong = entry.text_hmong || entry.hmong;
      if (hmong) {
        const hmongNorm = normalizeForAudioMatch(hmong);
        if (hmongNorm === clean) return entry;
        const firstOpt = normalizeForAudioMatch(hmong.split("/")[0]);
        if (firstOpt === clean) return entry;
      }
    }
    for (const entry of manifest) {
      const vi = entry.text_vi || entry.vi;
      if (vi) {
        const viNorm = normalizeForAudioMatch(vi);
        if (viNorm === clean) return entry;
        const firstOptVi = normalizeForAudioMatch(vi.split("/")[0]);
        if (firstOptVi === clean) return entry;
      }
    }
    for (const entry of manifest) {
      const hmong = entry.text_hmong || entry.hmong;
      if (hmong) {
        const hmongNorm = normalizeForAudioMatch(hmong);
        if (hmongNorm.length > 5 && clean.length > 5) {
          const ratio = Math.min(hmongNorm.length, clean.length) / Math.max(hmongNorm.length, clean.length);
          if (ratio >= 0.85 && (clean.includes(hmongNorm) || hmongNorm.includes(clean))) {
            return entry;
          }
        }
      }
      const vi = entry.text_vi || entry.vi;
      if (vi) {
        const viNorm = normalizeForAudioMatch(vi);
        if (viNorm.length > 5 && clean.length > 5) {
          const ratio = Math.min(viNorm.length, clean.length) / Math.max(viNorm.length, clean.length);
          if (ratio >= 0.85 && (clean.includes(viNorm) || viNorm.includes(clean))) {
            return entry;
          }
        }
      }
    }
    return null;
  }
  function normalizeInputCase(str) {
    if (!str) return "";
    const trimmed = str.trim();
    if (trimmed === trimmed.toUpperCase() && trimmed.length > 2 && /\p{Lu}/u.test(trimmed)) {
      const words = trimmed.split(/\s+/);
      const nameTokens = /* @__PURE__ */ new Set([
        "a",
        "b",
        "c",
        "v\xE0ng",
        "gi\xE0ng",
        "th\xE0o",
        "m\xF9a",
        "s\xF9ng",
        "l\u1EA7u",
        "l\xFD",
        "c\u01B0",
        "h\u1EDD",
        "tr\xE1ng",
        "p\xE1o",
        "s\xEDnh",
        "s\xFAa",
        "l\u1EED",
        "ch\xE1",
        "t\u1EE7a",
        "ph\u1EC1nh",
        "d\u01A1",
        "khang",
        "say",
        "v\u1EEB",
        "d\u1EE3",
        "m\u1EF7",
        "may",
        "c\xFAc",
        "d\u1EDF",
        "hoa",
        "b\u1EA7u",
        "ch\u1EE9",
        "t\xF9",
        "cong",
        "nguy\u1EC5n"
      ]);
      return words.map((w, idx) => {
        const low = w.toLowerCase();
        if (idx === 0 || nameTokens.has(low)) {
          return low.charAt(0).toUpperCase() + low.slice(1);
        }
        return low;
      }).join(" ");
    }
    return trimmed;
  }
  function checkFastCore(text, direction) {
    if (!text) return null;
    const key = text.toLowerCase().replace(/^[.,?!:;\s]+|[.,?!:;\s]+$/g, "").replace(/\s+/g, " ");
    if (direction === "vi_to_hmong") {
      return FAST_CORE_VI_TO_HMONG[key] || null;
    } else {
      return FAST_CORE_HMONG_TO_VI[key] || null;
    }
  }
  function buildQwenMessages(text, direction) {
    const isViToHmong = direction === "vi_to_hmong";
    const instruction = isViToHmong ? `D\u1ECBch t\u1EEB ti\u1EBFng Vi\u1EC7t sang ti\u1EBFng M\xF4ng (Ch\u1EEF M\xF4ng Vi\u1EC7t Nam).

V\u0103n b\u1EA3n c\u1EA7n d\u1ECBch:
${text}` : `D\u1ECBch t\u1EEB ti\u1EBFng M\xF4ng (Ch\u1EEF M\xF4ng Vi\u1EC7t Nam) sang ti\u1EBFng Vi\u1EC7t.

V\u0103n b\u1EA3n c\u1EA7n d\u1ECBch:
${text}`;
    return [
      { role: "system", content: MVN_SYSTEM_PROMPT },
      { role: "user", content: instruction }
    ];
  }
  function cleanLlamaTranslationOutput(raw) {
    if (!raw) return "";
    let cleaned = raw.replace(/^(Dịch từ tiếng Việt sang tiếng Mông|Dịch từ tiếng Mông sang tiếng Việt|Dịch sang tiếng Mông|Dịch sang tiếng Việt|Bản dịch|Chữ Mông Việt Nam|MVN|Tiếng Mông RPA|Hmong RPA|Hmong|RPA|Translation):\s*/i, "").trim();
    const firstLine = cleaned.split("\n")[0].trim();
    return firstLine || cleaned;
  }
  var nativeSpeechSequence, nativeAudioManifest, manifestLoading, MVN_SYSTEM_PROMPT, FAST_CORE_VI_TO_HMONG, FAST_CORE_HMONG_TO_VI, TranslatorService, translatorService;
  var init_translatorService = __esm({
    "js/services/translatorService.js"() {
      init_settingsService();
      nativeSpeechSequence = 0;
      nativeAudioManifest = null;
      manifestLoading = null;
      MVN_SYSTEM_PROMPT = "B\u1EA1n l\xE0 h\u1EC7 th\u1ED1ng d\u1ECBch thu\u1EADt song ng\u1EEF gi\u1EEFa ti\u1EBFng Vi\u1EC7t v\xE0 ti\u1EBFng M\xF4ng Vi\u1EC7t Nam (Ch\u1EEF M\xF4ng Vi\u1EC7t Nam - MVN). Ch\u1EC9 d\u1ECBch n\u1ED9i dung \u0111\u01B0\u1EE3c cung c\u1EA5p sang ng\xF4n ng\u1EEF \u0111\xEDch \u0111\u01B0\u1EE3c ch\u1EC9 \u0111\u1ECBnh. Khi d\u1ECBch sang ti\u1EBFng M\xF4ng, lu\xF4n lu\xF4n s\u1EED d\u1EE5ng CH\u1EEE M\xD4NG VI\u1EC6T NAM (v\u1EDBi c\xE1c nguy\xEAn \xE2m ti\u1EBFng Vi\u1EC7t \u0103, \xE2, \u0111, \xEA, \xF4, \u01A1, \u01B0 v\xE0 c\xE1c k\xFD hi\u1EC7u thanh \u0111i\u1EC7u z, x, r, s, v, l). Gi\u1EEF nguy\xEAn \xFD ngh\u0129a, t\xEAn ri\xEAng, ch\u1EE9c danh v\xE0 c\xE1c t\u1EEB m\u01B0\u1EE3n h\xE0nh ch\xEDnh n\u1EBFu c\xF3. Kh\xF4ng gi\u1EA3i th\xEDch, kh\xF4ng th\xEAm b\u1EDBt th\xF4ng tin ngo\xE0i v\u0103n b\u1EA3n c\u1EA7n d\u1ECBch.";
      FAST_CORE_VI_TO_HMONG = {
        "xin ch\xE0o": "Nhox z\xF4ngx",
        "ch\xE0o": "Nhox z\xF4ngx",
        "ch\xE0o b\u1EA1n": "Nhox z\xF4ngx",
        "ch\xE0o anh": "Nhox z\xF4ngx",
        "ch\xE0o ch\u1ECB": "Nhox z\xF4ngx",
        "ch\xE0o b\xE1c": "Nhox z\xF4ngx",
        "ch\xE0o b\xE0 con": "Nhox z\xF4ngx p\xEAx x\xEAnhv",
        "xin ch\xE0o m\u1ED9t hai ba b\u1ED1n": "Nhox z\xF4ngx, iz oz p\xEAz plauv",
        "xin ch\xE0o m\u1ED9t hai ba b\u1ED1n m\u1ED9t hai ba b\u1ED1n": "Nhox z\xF4ngx, iz oz p\xEAz plauv, iz oz p\xEAz plauv",
        "m\u1ED9t hai ba b\u1ED1n": "Iz oz p\xEAz plauv",
        "m\u1ED9t hai ba b\u1ED1n m\u1ED9t hai ba b\u1ED1n": "Iz oz p\xEAz plauv, iz oz p\xEAz plauv",
        "m\u1ED9t": "Iz",
        "hai": "Oz",
        "ba": "P\xEAz",
        "b\u1ED1n": "Plauv",
        "n\xC4\u0192m": "Pux",
        "s\xE1u": "Ch\u01A1\u01B0v",
        "b\u1EA3y": "Xang\u0303",
        "t\xE1m": "Yi\xEAz",
        "ch\xEDn": "Cu\xF4x",
        "m\u01B0\u1EDDi": "G\xE2u",
        "b\u1EA1n t\xEAn l\xE0 g\xEC": "Cox npe hu li cas?",
        "b\xE1c t\xEAn l\xE0 g\xEC": "Cox npe hu li cas?",
        "anh t\xEAn l\xE0 g\xEC": "Cox npe hu li cas?",
        "ch\u1ECB t\xEAn l\xE0 g\xEC": "Cox npe hu li cas?",
        "t\xEAn b\u1EA1n l\xE0 g\xEC": "Cox npe hu li cas?",
        "t\xEAn b\xE1c l\xE0 g\xEC": "Cox npe hu li cas?",
        "b\u1EA1n h\u1ECD t\xEAn l\xE0 g\xEC": "Cox npe hu li cas?",
        "b\u1EA1n bao nhi\xEAu tu\u1ED5i": "Cox muaj pes tsawg xyoo?",
        "b\xE1c bao nhi\xEAu tu\u1ED5i": "Cox muaj pes tsawg xyoo?",
        "b\u1EA1n \u0111i \u0111\xE2u \u0111\u1EA5y": "Cox mus qhov twg?",
        "b\xE1c \u0111i \u0111\xE2u \u0111\u1EA5y": "Cox mus qhov twg?",
        "m\u1EDDi ng\u1ED3i": "Thov cawz zaum",
        "m\u1EDDi b\xE1c ng\u1ED3i": "Thov cawz zaum",
        "m\u1EDDi anh ng\u1ED3i": "Thov cawz zaum",
        "u\u1ED1ng n\u01B0\u1EDBc \u0111i": "Thov cawz h\xE2uk \u0111\xEAx",
        "m\u1EDDi u\u1ED1ng n\u01B0\u1EDBc": "Thov cawz h\xE2uk \u0111\xEAx",
        "\u0111\xFAng r\u1ED3i": "Yog lawm",
        "kh\xF4ng ph\u1EA3i": "Tsis yog",
        "t\xF4i kh\xF4ng bi\u1EBFt": "Kuv tsis paub",
        "t\xF4i hi\u1EC3u r\u1ED3i": "Kuv to taub lawm",
        "c\u1EA3m \u01A1n": "Ua tsangz",
        "c\u1EA3m \u01A1n b\xE0 con": "Ua tsangz p\xEAx x\xEAnhv",
        "t\u1EA1m bi\u1EC7t": "Sib ntsib dua",
        "c\xF4ng an x\xE3": "C\xF4ng an x\xE3",
        "ch\xFAng t\xF4i l\xE0 c\xF4ng an x\xE3": "P\xEAz zos c\xF4ng an x\xE3",
        "ch\xFAng t\xF4i l\xE0 c\xF4ng an x\xE3 nguy\u1EC5n hu\u1EC7": "P\xEAz zos c\xF4ng an x\xE3 Nguy\u1EC5n Hu\u1EC7",
        "ch\xE0o b\xE0 con ch\xFAng t\xF4i l\xE0 c\xF4ng an x\xE3 nguy\u1EC5n hu\u1EC7": "Nhox z\xF4ngx p\xEAx x\xEAnhv, p\xEAz zos c\xF4ng an x\xE3 Nguy\u1EC5n Hu\u1EC7",
        "c\u0103n c\u01B0\u1EDBc": "Th\u1EBB c\u0103n c\u01B0\u1EDBc",
        "c\u0103n c\u01B0\u1EDBc c\xF4ng d\xE2n": "Th\u1EBB c\u0103n c\u01B0\u1EDBc c\xF4ng d\xE2n",
        "l\xE0m c\u0103n c\u01B0\u1EDBc": "Ua th\u1EBB c\u0103n c\u01B0\u1EDBc"
      };
      FAST_CORE_HMONG_TO_VI = {
        "nhox z\xF4ngx": "Xin ch\xE0o",
        "nhox zongx": "Xin ch\xE0o",
        "nhoz j\xF4ng": "Xin ch\xE0o",
        "nhoz jong": "Xin ch\xE0o",
        "nhox z\xF4ngx p\xEAx x\xEAnhv": "Ch\xE0o b\xE0 con",
        "nhox zongx pex xenhv": "Ch\xE0o b\xE0 con",
        "cox npe hu li cas": "B\u1EA1n t\xEAn l\xE0 g\xEC?",
        "cox npe hu li cas?": "B\u1EA1n t\xEAn l\xE0 g\xEC?",
        "cox muaj pes tsawg xyoo": "B\u1EA1n bao nhi\xEAu tu\u1ED5i?",
        "cox muaj pes tsawg xyoo?": "B\u1EA1n bao nhi\xEAu tu\u1ED5i?",
        "cox mus qhov twg": "B\u1EA1n \u0111i \u0111\xE2u \u0111\u1EA5y?",
        "thov cawz zaum": "M\u1EDDi ng\u1ED3i",
        "thov cawz hauk dex": "M\u1EDDi u\u1ED1ng n\u01B0\u1EDBc",
        "thov cawz h\xE2uk \u0111\xEAx": "M\u1EDDi u\u1ED1ng n\u01B0\u1EDBc",
        "yog lawm": "\u0110\xFAng r\u1ED3i",
        "tsis yog": "Kh\xF4ng ph\u1EA3i",
        "kuv tsis paub": "T\xF4i kh\xF4ng bi\u1EBFt",
        "kuv to taub lawm": "T\xF4i hi\u1EC3u r\u1ED3i",
        "ua tsangz": "C\u1EA3m \u01A1n",
        "sib ntsib dua": "T\u1EA1m bi\u1EC7t",
        "iz oz p\xEAz plauv": "M\u1ED9t hai ba b\u1ED1n",
        "p\xEAz zos c\xF4ng an x\xE3": "Ch\xFAng t\xF4i l\xE0 C\xF4ng an x\xE3"
      };
      TranslatorService = class {
        constructor() {
          loadNativeAudioManifest();
        }
        blobToBase64(blob) {
          return new Promise((resolve, reject) => {
            const reader = new FileReader();
            reader.onloadend = () => {
              const res = reader.result || "";
              const base64 = res.includes(",") ? res.split(",")[1] : res;
              resolve(base64);
            };
            reader.onerror = reject;
            reader.readAsDataURL(blob);
          });
        }
        /**
         * Transcribe recorded audio blob into text using Sherpa-ONNX Zipformer ASR
         */
        async transcribe(audioBlob, direction = "vi_to_hmong") {
          if (!audioBlob || audioBlob.size < 500) {
            console.warn("[!] transcribe: File ghi \xE2m r\u1ED7ng ho\u1EB7c qu\xE1 nh\u1ECF");
            return "";
          }
          const isRealAndroid = typeof window.AndroidLlama !== "undefined" && !window.AndroidLlama._isWebMock;
          if (isRealAndroid) {
            if (direction === "hmong_to_vi" && typeof window.AndroidLlama.transcribeHmongWav === "function") {
              try {
                console.log("[*] \u0110ang g\u1ECDi Native Streaming Zipformer ASR Ch\u1EEF M\xF4ng VN offline tr\xEAn thi\u1EBFt b\u1ECB...");
                const b64 = await this.blobToBase64(audioBlob);
                const text = window.AndroidLlama.transcribeHmongWav(b64);
                if (text && text.trim().length > 0) {
                  console.log("[\u2713] Zipformer Hmong Native nh\u1EADn di\u1EC7n:", text);
                  return text.trim();
                }
              } catch (e) {
                console.warn("[!] L\u1ED7i g\u1ECDi Zipformer Hmong:", e);
              }
            } else if (direction === "vi_to_hmong" && typeof window.AndroidLlama.transcribeViWav === "function") {
              try {
                console.log("[*] \u0110ang g\u1ECDi Native Zipformer ASR Ti\u1EBFng Vi\u1EC7t 30M INT8 offline tr\xEAn thi\u1EBFt b\u1ECB...");
                const b64 = await this.blobToBase64(audioBlob);
                const text = window.AndroidLlama.transcribeViWav(b64);
                if (text && text.trim().length > 0) {
                  console.log("[\u2713] Zipformer Ti\u1EBFng Vi\u1EC7t Native nh\u1EADn di\u1EC7n:", text);
                  return text.trim();
                }
              } catch (e) {
                console.warn("[!] L\u1ED7i g\u1ECDi Zipformer Ti\u1EBFng Vi\u1EC7t:", e);
              }
            }
          } else if (window.AndroidLlama && window.AndroidLlama._isWebMock) {
            try {
              const b64 = await this.blobToBase64(audioBlob);
              const fn = direction === "hmong_to_vi" ? window.AndroidLlama.transcribeHmongWav : window.AndroidLlama.transcribeViWav;
              const text = await fn(b64);
              if (text && text.trim().length > 0) return text.trim();
            } catch (e) {
            }
          }
          return "";
        }
        /**
         * Dừng phát âm thanh ngay lập tức trên mọi kênh (Native MediaPlayer, Native TTS, Web Speech)
         */
        stopSpeaking() {
          const hasAndroid = typeof window.AndroidLlama !== "undefined";
          if (hasAndroid && typeof window.AndroidLlama.stopSpeaking === "function") {
            window.AndroidLlama.stopSpeaking();
          }
          if ("speechSynthesis" in window) {
            window.speechSynthesis.cancel();
          }
        }
        /**
         * Translate text between Vietnamese and Hmong using Neural AI Engine (Llama-3.2-1B MôngLink)
         * Does NOT query the dictionary corpus.
         */
        async translate(text, direction = "vi_to_hmong") {
          const cleanInput = text.trim();
          if (!cleanInput) {
            return { original: "", translation: "", isHmongTranslation: direction === "vi_to_hmong", source: "empty" };
          }
          const normalized = normalizeInputCase(cleanInput);
          const fastMatch = checkFastCore(normalized, direction);
          if (fastMatch) {
            return {
              original: cleanInput,
              translation: fastMatch,
              isHmongTranslation: direction === "vi_to_hmong",
              source: "verified_core_lexicon"
            };
          }
          const webBridge = window.AndroidLlama && window.AndroidLlama._isWebMock ? window.AndroidLlama : null;
          const llamaServerUrls = webBridge ? [webBridge.apiUrl("/v1/chat/completions")] : typeof window.AndroidLlama !== "undefined" ? ["http://127.0.0.1:8080/v1/chat/completions"] : [];
          const messages = buildQwenMessages(normalized, direction);
          for (const lUrl of llamaServerUrls) {
            try {
              const controller = new AbortController();
              const timeoutId = setTimeout(() => controller.abort(), webBridge ? 6e4 : 8e3);
              const res = await fetch(lUrl, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                  messages,
                  max_tokens: 64,
                  temperature: 0.1,
                  repeat_penalty: 1.2
                }),
                signal: controller.signal
              });
              clearTimeout(timeoutId);
              if (res.ok) {
                const data = await res.json();
                let rawOutput = data?.choices?.[0]?.message?.content || "";
                const cleanTranslation = cleanLlamaTranslationOutput(rawOutput);
                if (cleanTranslation) {
                  return {
                    original: cleanInput,
                    translation: cleanTranslation,
                    isHmongTranslation: direction === "vi_to_hmong",
                    source: "native_on_device_ai"
                  };
                }
              }
            } catch (e) {
            }
          }
          if (typeof window.AndroidLlama !== "undefined" && window.AndroidLlama._isWebMock && nativeAudioManifest) {
            const match = findAudioMatch(cleanInput, nativeAudioManifest);
            if (match) {
              const trans = direction === "vi_to_hmong" ? match.text_hmong || match.hmong : match.text_vi || match.vi;
              if (trans) {
                return {
                  original: cleanInput,
                  translation: trans,
                  isHmongTranslation: direction === "vi_to_hmong",
                  source: "web_preview_manifest"
                };
              }
            }
          }
          return {
            original: cleanInput,
            translation: "",
            errorMessage: "Ch\u01B0a k\u1EBFt n\u1ED1i \u0111\u01B0\u1EE3c b\u1ED9 m\xE1y d\u1ECBch. H\xE3y ki\u1EC3m tra tr\u1EA1ng th\xE1i AI trong C\xE0i \u0111\u1EB7t.",
            isHmongTranslation: direction === "vi_to_hmong",
            source: "ai_offline",
            isError: true
          };
        }
        /**
         * Translate text with real-time token/word streaming (ChatGPT & Gemini style).
         * Stream rate naturally matches the phone's native inference speed when running on device,
         * or smooth adaptive typewriter pacing in mock/preview environments.
         *
         * @param {string} text - Source sentence
         * @param {string} direction - 'vi_to_hmong' | 'hmong_to_vi'
         * @param {Object} callbacks
         * @param {function(string, string): void} callbacks.onToken - Called per token (chunk, accumulatedText)
         * @param {function(Object): void} callbacks.onComplete - Called when translation finishes
         * @param {function(Object): void} callbacks.onError - Called on error
         */
        async translateStream(text, direction = "vi_to_hmong", { onToken = () => {
        }, onComplete = () => {
        }, onError = () => {
        } } = {}) {
          const cleanInput = text.trim();
          if (!cleanInput) {
            const res = { original: "", translation: "", isHmongTranslation: direction === "vi_to_hmong", source: "empty" };
            onComplete(res);
            return res;
          }
          const normalized = normalizeInputCase(cleanInput);
          const fastMatch = checkFastCore(normalized, direction);
          if (fastMatch) {
            const words = fastMatch.split(" ");
            let acc = "";
            for (let i = 0; i < words.length; i++) {
              const w = (i > 0 ? " " : "") + words[i];
              acc += w;
              onToken(w, acc);
              await new Promise((r) => setTimeout(r, 26));
            }
            const res = {
              original: cleanInput,
              translation: fastMatch,
              isHmongTranslation: direction === "vi_to_hmong",
              source: "verified_core_lexicon"
            };
            onComplete(res);
            return res;
          }
          const isRealAndroid = typeof window.AndroidLlama !== "undefined" && !window.AndroidLlama._isWebMock;
          const llamaServerUrls = !isRealAndroid && window.AndroidLlama && window.AndroidLlama._isWebMock ? [window.AndroidLlama.apiUrl("/v1/chat/completions")] : isRealAndroid || typeof window.AndroidLlama !== "undefined" ? ["http://127.0.0.1:8080/v1/chat/completions"] : [];
          const messages = buildQwenMessages(normalized, direction);
          for (const lUrl of llamaServerUrls) {
            let attempts = 0;
            const maxAttempts = 15;
            let streamSucceeded = false;
            while (attempts < maxAttempts) {
              attempts++;
              try {
                const controller = new AbortController();
                const timeoutId = setTimeout(() => controller.abort(), 12e3);
                const res = await fetch(lUrl, {
                  method: "POST",
                  headers: { "Content-Type": "application/json" },
                  body: JSON.stringify({
                    messages,
                    max_tokens: 64,
                    temperature: 0.1,
                    repeat_penalty: 1.2,
                    stream: true
                  }),
                  signal: controller.signal
                });
                clearTimeout(timeoutId);
                if (res.ok && res.body) {
                  streamSucceeded = true;
                  const reader = res.body.getReader();
                  const decoder = new TextDecoder("utf-8");
                  let buffer = "";
                  let fullOutput = "";
                  while (true) {
                    const { done, value } = await reader.read();
                    if (done) break;
                    buffer += decoder.decode(value, { stream: true });
                    const lines = buffer.split("\n");
                    buffer = lines.pop();
                    for (const line of lines) {
                      const trimmed = line.trim();
                      if (!trimmed || !trimmed.startsWith("data:")) continue;
                      if (trimmed === "data: [DONE]") continue;
                      try {
                        const json = JSON.parse(trimmed.slice(5).trim());
                        const content = json.choices?.[0]?.delta?.content;
                        if (content) {
                          fullOutput += content;
                          let display = cleanLlamaTranslationOutput(fullOutput);
                          onToken(content, display.trim());
                        }
                      } catch (e) {
                      }
                    }
                  }
                  let finalClean = cleanLlamaTranslationOutput(fullOutput);
                  if (finalClean) {
                    const result = {
                      original: cleanInput,
                      translation: finalClean,
                      isHmongTranslation: direction === "vi_to_hmong",
                      source: "native_on_device_ai"
                    };
                    onComplete(result);
                    return result;
                  }
                }
              } catch (e) {
                const isAndroid = typeof window.AndroidLlama !== "undefined" && !window.AndroidLlama._isWebMock;
                const isAiStarting2 = isAndroid && typeof window.AndroidLlama.isAiReady === "function" && !window.AndroidLlama.isAiReady();
                if ((isAiStarting2 || isAndroid) && attempts < maxAttempts) {
                  onToken("", "\u26A1 \u0110ang n\u1EA1p m\xF4 h\xECnh AI... s\u1EBD d\u1ECBch ngay");
                  await new Promise((r) => setTimeout(r, 500));
                  continue;
                }
                console.warn("[translateStream] Native SSE failed or unavailable:", e);
                break;
              }
            }
            if (streamSucceeded) break;
          }
          try {
            const standardRes = await this.translate(cleanInput, direction);
            if (standardRes && !standardRes.isError && standardRes.translation) {
              const words = standardRes.translation.split(" ");
              let accumulated = "";
              for (let i = 0; i < words.length; i++) {
                const w = (i > 0 ? " " : "") + words[i];
                accumulated += w;
                onToken(w, accumulated);
                await new Promise((r) => setTimeout(r, 30));
              }
              onComplete(standardRes);
              return standardRes;
            }
          } catch (e) {
          }
          const isAiStarting = typeof window.AndroidLlama !== "undefined" && typeof window.AndroidLlama.isAiReady === "function" && !window.AndroidLlama.isAiReady();
          const errMsg = isAiStarting ? "M\xF4 h\xECnh AI \u0111ang \u0111\u01B0\u1EE3c n\u1EA1p v\xE0o m\xE1y, vui l\xF2ng \u0111\u1EE3i trong gi\xE2y l\xE1t..." : "Ch\u01B0a k\u1EBFt n\u1ED1i \u0111\u01B0\u1EE3c b\u1ED9 m\xE1y d\u1ECBch. H\xE3y ki\u1EC3m tra tr\u1EA1ng th\xE1i AI trong C\xE0i \u0111\u1EB7t.";
          const errRes = {
            original: cleanInput,
            translation: "",
            errorMessage: errMsg,
            isHmongTranslation: direction === "vi_to_hmong",
            source: "ai_offline",
            isError: true
          };
          onError(errRes);
          return errRes;
        }
        /**
         * Audio Synthesizer (TTS)
         * Priority:
         * 1. Cached Base64 WAV from server
         * 2. Native Hmong audio pack (for Hmong content â€” real human voice recordings)
         * 3. Android Web Speech API (for Vietnamese â€” works offline with downloaded language pack)
         * 4. Tone generator fallback
         */
        /**
         * Audio Synthesizer (TTS)
         * Priority:
         * 1. Android Native Bridge MediaPlayer (for 278 real human voice WAV recordings)
         * 2. Android Native Bridge TextToSpeech (for Vietnamese and Hmong phonetic synthesis)
         * 3. Browser fallback (speechSynthesis & HTML5 Audio)
         */
        async speak(text, lang = "vi-VN", originalText = "", customRate = null) {
          const settings = settingsService.getSettings();
          const rate = customRate !== null ? customRate : settings.speechRate || 0.85;
          const hasAndroid = typeof window.AndroidLlama !== "undefined";
          console.log(`[TTS] speak() called: lang="${lang}", text="${text}", originalText="${originalText}"`);
          const manifest = await loadNativeAudioManifest();
          if (manifest && manifest.length > 0) {
            let matchEntry = null;
            if (originalText && originalText.trim()) {
              matchEntry = findNativeAudio(originalText.trim(), manifest);
            }
            if (!matchEntry && text && text.trim()) {
              matchEntry = findNativeAudio(text.trim(), manifest);
            }
            if (matchEntry) {
              const audioFile = matchEntry.file || matchEntry.filename;
              console.log(`[TTS] \u2713 Kh\u1EDBp audio b\u1EA3n \u0111\u1ECBa: ${audioFile} cho c\xE2u "${originalText || text}"`);
              if (hasAndroid && typeof window.AndroidLlama.playNativeAudioFile === "function") {
                const success = await playNativeAndWait(
                  (id) => window.AndroidLlama.playNativeAudioFile(`audio/${audioFile}`, id)
                );
                if (success) return;
              }
              return this.playLocalAudio(`./audio/${audioFile}`, rate);
            }
          }
          if (hasAndroid && typeof window.AndroidLlama.speakNative === "function") {
            let nativeText = text;
            let rateForNative = rate;
            let pitchForNative = 1;
            if (lang === "hmn") {
              nativeText = this.hmongRpaToPhonetic(text);
              rateForNative = 0.9 * rate;
              pitchForNative = 0.92;
              console.log(`[TTS] Android Native TTS ph\xE1t \xE2m ti\u1EBFng M\xF4ng qua \xE2m v\u1ECB: "${nativeText}"`);
            } else {
              console.log(`[TTS] Android Native TTS ph\xE1t \xE2m ti\u1EBFng Vi\u1EC7t: "${text}"`);
            }
            const played = await playNativeAndWait(
              (id) => window.AndroidLlama.speakNative(nativeText, "vi", rateForNative, pitchForNative, id)
            );
            if (played) return;
          }
          return new Promise((resolve) => {
            if ("speechSynthesis" in window) {
              window.speechSynthesis.cancel();
              const voices = window.speechSynthesis.getVoices();
              const vietnameseVoice = voices.find(
                (voice) => /^vi(?:[-_]|$)/i.test(voice.lang)
              ) || voices[0] || null;
              const speechText = lang === "hmn" ? this.hmongRpaToPhonetic(text) : text;
              const utterance = new SpeechSynthesisUtterance(speechText);
              if (vietnameseVoice) {
                utterance.voice = vietnameseVoice;
              }
              utterance.lang = vietnameseVoice?.lang || "vi-VN";
              utterance.rate = lang === "hmn" ? 0.9 * rate : rate;
              utterance.pitch = lang === "hmn" ? 0.92 : 1;
              utterance.onend = () => resolve();
              utterance.onerror = () => resolve();
              window.speechSynthesis.speak(utterance);
            } else {
              resolve();
            }
          });
        }
        /**
        * Convert Hmong text to phonetic Vietnamese syllables for natural voice synthesis.
        * SMART CODE-SWITCHING: Preserves Vietnamese loan words, administrative terms, and acronyms
        * intact so they sound crystal clear, while converting Hmong words to natural phonetics.
        */
        hmongRpaToPhonetic(hmongText) {
          if (!hmongText) return "";
          const cleanText = hmongText.replace(/\[.*?\]:?/g, "");
          const words = cleanText.split(/\s+/);
          const VI_TONAL_CHARS = /[áàảãạắằẳẵặấầẩẫậéèẻẽẹếềểễệíìỉĩịóòỏõọốồổỗộớờởỡợúùủũụứừửữựýỳỷỹỵđ]/i;
          const KNOWN_VI_WORDS = /* @__PURE__ */ new Set([
            "c\xF4ng",
            "an",
            "x\xE3",
            "th\u1EBB",
            "c\u0103n",
            "c\u01B0\u1EDBc",
            "\u1EE9ng",
            "d\u1EE5ng",
            "bi\xEAn",
            "b\u1EA3n",
            "s\u1ED5",
            "h\u1ED9",
            "kh\u1EA9u",
            "ph\xE1p",
            "lu\u1EADt",
            "nh\xE0",
            "n\u01B0\u1EDBc",
            "nguy\u1EC5n",
            "hu\u1EC7",
            "quy",
            "\u0111\u1ECBnh",
            "th\xF4ng",
            "tin",
            "c\xE1",
            "nh\xE2n",
            "gi\u1EA5y",
            "khai",
            "sinh",
            "t\u1EA1m",
            "tr\xFA",
            "v\u1EAFng",
            "th\u01B0\u1EDDng",
            "v\u0169",
            "kh\xED",
            "ph\xE1o",
            "n\u1ED5",
            "s\u1EA1t",
            "l\u1EDF",
            "m\u1EA1ng",
            "xe",
            "\u0111\u01A1n",
            "th\u1EE7",
            "t\u1EE5c",
            "h\u1EE3p",
            "t\xE1c",
            "ph\u1ED1i",
            "thay",
            "th\u1EBF",
            "ki\u1EC3m",
            "tra",
            "ph\u1EE5",
            "tr\xE1ch",
            "vi\u1EC7c",
            "b\u1EA3o",
            "\u0111\u1EA3m",
            "to\xE0n",
            "d\xE2n"
          ]);
          const SPECIAL_EXPANSIONS = {
            "vneid": "v\xEA en ai \u0111i",
            "cccd": "c\u0103n c\u01B0\u1EDBc c\xF4ng d\xE2n",
            "cmnd": "ch\u1EE9ng minh nh\xE2n d\xE2n",
            "chip": "ch\xEDp"
          };
          const DIRECT_MVN_PHONETIC = {
            "nhox": "nh\xF2",
            "z\xF4ngx": "d\xF4\xF4ng",
            "p\xEAx": "p\xEA",
            "x\xEAnhv": "x\u1EC7nh",
            "p\xEAz": "p\u1EBF",
            "zos": "d\xF2",
            "cox": "c\u1ECD",
            "ts\xEAr": "tr\xEA",
            "n\xEAnhs": "n\u1EC1nh",
            "cev": "c\u1ECD",
            "faz": "f\xE1",
            "u\xF4": "u\xF4",
            "ts\xE2uk": "trau",
            "tsuv": "tr\u0169",
            "mu\xF4x": "mu\xF4",
            "c\xEAr": "c\xEA",
            "roob": "r\xF4ng",
            "\u0111\xEAx": "\u0111\u1EBF",
            "tuz": "t\xFA",
            "khej": "kh\u1EBB",
            "hauv": "h\u1EA3u",
            "xov": "x\u1ED1",
            "t\xF4ng": "t\xF4ng",
            "nt\u01A1\u01B0r": "\u0111\u01A1\u01B0",
            "yug": "d\u1EE5",
            "m\xEAnhu\xF4r": "m\xEAn-nhu\xF4",
            "menhu\xF4r": "m\xEAn-nhu\xF4",
            "j\xEAx": "d\u1EBF",
            "jok": "d\u1ECD",
            "muk": "m\xF9",
            "tu\xF4x": "tu\xF4",
            "tshuaj": "tru\u1EA3",
            "y\xEAx": "y\xE9ng",
            "t\xEAz": "t\u1EBF",
            "zais": "d\xE0i",
            "nyiaz": "nh\u1ECB",
            "khangz": "kh\xF2ng",
            "txoj": "tr\u1ECFi",
            "cai": "cai",
            "qhia": "khi\u1EA3",
            "chav": "tr\xE3",
            "zis": "d\xEC",
            "paz": "p\xE1"
          };
          const VOCAB_MAP = {
            "nyob": "nh\xF3",
            "zoo": "d\xF4\xF4ng",
            "txiv": "ch\xED",
            "ntxawm": "ch\u1EA7m",
            "nej": "n\xEA",
            "peb": "p\xEA",
            "yog": "y\xF2",
            "tub": "t\xFA",
            "ceev": "ch\u1EBF",
            "xwm": "s\u1EEB",
            "xam": "x\u1EA1m",
            "tuaj": "tu\u1EA3",
            "xyuas": "xu\xE0",
            "tsev": "tr\u1EBD",
            "neeg": "n\xE8ng",
            "khiav": "khi\u1EA3",
            "hauj": "h\u1EA3u",
            "lwm": "l\u1EEBm",
            "nom": "nom",
            "tswv": "tr\u1EE9",
            "pej": "p\xEA",
            "xeem": "x\xE8ng",
            "kwv": "c\u1EE9",
            "tij": "t\u1EC9",
            "haiv": "h\u1EA3i",
            "ntawv": "\u0111\u01A1\u01B0",
            "qhia": "khi\u1EA3",
            "tus": "tu",
            "kheej": "kh\u1EC3nh",
            "phau": "ph\xE2u",
            "sau": "sao",
            "npe": "mpe",
            "ib": "\xEDp",
            "ntus": "t\xF9",
            "xov": "x\u1ED1",
            "ntiv": "\u0111\xED",
            "tes": "t\xE8",
            "nias": "ni\xE0",
            "yees": "d\xE8ng",
            "duab": "\u0111u\xE1",
            "cai": "cai",
            "luam": "lu\xE0m",
            "txoj": "tr\u1ECFi",
            "ua": "u\xF4",
            "txhaum": "th\u1EA7m",
            "phem": "ph\xE8m",
            "sab": "s\xE1p",
            "nyiag": "nh\u1ECB",
            "khoom": "kh\xF2ng",
            "yeeb": "y\xE9ng",
            "tshuaj": "tru\u1EA3",
            "muag": "m\u1EE5a",
            "quav": "qu\xE3",
            "phom": "ph\xF2",
            "kws": "c\u1EEB",
            "xuas": "su\xE0",
            "muab": "mu\xE1",
            "rau": "rau",
            "hla": "hla",
            "ciam": "chi\xE0m",
            "teb": "t\xE8",
            "tsis": "tr\xEC",
            "raws": "r\u1EA7u",
            "zais": "d\xE0i",
            "dag": "\u0111\u1EA1",
            "ntxias": "tr\xECa",
            "haus": "h\xE0u",
            "cawv": "c\u1EA7u",
            "tsav": "tr\xE1",
            "tsheb": "tr\xE9p",
            "kaus": "c\u1EA7u",
            "mom": "mom",
            "hlau": "lau",
            "koj": "c\u1ECF",
            "zaum": "d\xE2u",
            "ncaj": "tr\u1EA3",
            "saib": "s\u1EA3i",
            "koob": "c\xF4ng",
            "plaub": "pl\xE1u",
            "hau": "h\xE2u",
            "kho": "kho",
            "kom": "com",
            "thiaj": "thi\u1EA3",
            "xoo": "x\xF4ng",
            "xis": "x\xEC",
            "iav": "i\u1EA3",
            "tshuab": "tshu\xE1",
            "ntes": "\u0111\xE8",
            "hnub": "n\xFA",
            "yug": "d\u1EE5",
            "puas": "pu\xE0",
            "nraim": "n\u1EA1i",
            "ces": "ch\xE8",
            "ntawm": "\u0111\u1EA7m",
            "qhov": "kh\u1ED1",
            "no": "no",
            "zos": "d\xF2",
            "txawv": "tr\u1EA7u",
            "chaws": "ch\u1EA7u",
            "leev": "l\u1EBF",
            "twg": "t\u1EEB",
            "mus": "m\xF9",
            "suav": "su\xE1",
            "deb": "\u0111\xE8",
            "tsoom": "tr\xF4ng",
            "fwv": "ph\u1EEB",
            "txwv": "tr\u1EEB",
            "pub": "p\xFA",
            "siv": "s\u0129",
            "tua": "tu\xF4",
            "tsiaj": "tri\u1EA3",
            "vim": "v\u1ECB",
            "txaus": "tr\u1EA7u",
            "ntshai": "tr\u1EA3i",
            "heev": "h\u1EBF",
            "nqa": "c\xE1",
            "nplua": "plu\xE0",
            "tseem": "tr\xE8ng",
            "tau": "tau",
            "qhuas": "khu\xE0"
          };
          const TONE_MAP = {
            "a": { b: "\xE1", j: "\u1EA3", m: "\xE0", d: "\xE0", v: "\xE3", s: "\xE0", g: "\u1EA1", "": "a" },
            "e": { b: "\xE9", j: "\u1EBB", m: "\xE8", d: "\xE8", v: "\u1EBD", s: "\xE8", g: "\u1EB9", "": "e" },
            "i": { b: "\xED", j: "\u1EC9", m: "\xEC", d: "\xEC", v: "\u0129", s: "\xEC", g: "\u1ECB", "": "i" },
            "o": { b: "\xF3", j: "\u1ECF", m: "\xF2", d: "\xF2", v: "\xF5", s: "\xF2", g: "\u1ECD", "": "o" },
            "u": { b: "\xFA", j: "\u1EE7", m: "\xF9", d: "\xF9", v: "\u0169", s: "\xF9", g: "\u1EE5", "": "u" },
            "\u01B0": { b: "\u1EE9", j: "\u1EED", m: "\u1EEB", d: "\u1EEB", v: "\u1EEF", s: "\u1EEB", g: "\u1EF1", "": "\u01B0" },
            "\xE2": { b: "\u1EA5", j: "\u1EA9", m: "\u1EA7", d: "\u1EA7", v: "\u1EAB", s: "\u1EA7", g: "\u1EAD", "": "\xE2" },
            "\xEA": { b: "\u1EBF", j: "\u1EC3", m: "\u1EC1", d: "\u1EC1", v: "\u1EC5", s: "\u1EC1", g: "\u1EC7", "": "\xEA" },
            "\xF4": { b: "\u1ED1", j: "\u1ED5", m: "\u1ED3", d: "\u1ED3", v: "\u1ED7", s: "\u1ED3", g: "\u1ED9", "": "\xF4" }
          };
          const phoneticWords = [];
          for (let rawWord of words) {
            if (!rawWord) continue;
            let punct = "";
            while (rawWord && /[,.!?;:]/.test(rawWord[rawWord.length - 1])) {
              punct = rawWord[rawWord.length - 1] + punct;
              rawWord = rawWord.slice(0, -1);
            }
            const clean = rawWord.toLowerCase();
            if (!clean) continue;
            if (SPECIAL_EXPANSIONS[clean]) {
              phoneticWords.push(SPECIAL_EXPANSIONS[clean] + punct);
              continue;
            }
            if (KNOWN_VI_WORDS.has(clean) || VI_TONAL_CHARS.test(clean)) {
              phoneticWords.push(rawWord + punct);
              continue;
            }
            if (DIRECT_MVN_PHONETIC[clean]) {
              phoneticWords.push(DIRECT_MVN_PHONETIC[clean] + punct);
              continue;
            }
            if (VOCAB_MAP[clean]) {
              phoneticWords.push(VOCAB_MAP[clean] + punct);
              continue;
            }
            const tones = ["b", "j", "m", "d", "v", "s", "g"];
            const lastChar = clean[clean.length - 1];
            const hasTone = clean.length > 1 && tones.includes(lastChar);
            const tone = hasTone ? lastChar : "";
            let stem = hasTone ? clean.slice(0, -1) : clean;
            if (stem.startsWith("txh")) stem = "th" + stem.slice(3);
            else if (stem.startsWith("tx")) stem = "ch" + stem.slice(2);
            else if (stem.startsWith("tsh")) stem = "tr" + stem.slice(3);
            else if (stem.startsWith("ts")) stem = "tr" + stem.slice(2);
            else if (stem.startsWith("ny")) stem = "nh" + stem.slice(2);
            else if (stem.startsWith("hl")) stem = "l" + stem.slice(2);
            else if (stem.startsWith("hm")) stem = "m" + stem.slice(2);
            else if (stem.startsWith("hn")) stem = "n" + stem.slice(2);
            else if (stem.startsWith("qh")) stem = "kh" + stem.slice(2);
            else if (stem.startsWith("q")) stem = "c" + stem.slice(1);
            else if (stem.startsWith("x")) stem = "s" + stem.slice(1);
            else if (stem.startsWith("z")) stem = "d" + stem.slice(1);
            else if (stem.startsWith("c")) stem = "ch" + stem.slice(1);
            stem = stem.replace(/aw/g, "\xE2u").replace(/oo/g, "\xF4ng").replace(/ee/g, "\xEAng").replace(/w/g, "\u01B0");
            if (tone) {
              for (let i = stem.length - 1; i >= 0; i--) {
                const ch = stem[i];
                if (TONE_MAP[ch]) {
                  const tonedChar = TONE_MAP[ch][tone] || ch;
                  stem = stem.slice(0, i) + tonedChar + stem.slice(i + 1);
                  break;
                }
              }
            }
            phoneticWords.push(stem + punct);
          }
          return phoneticWords.join(" ");
        }
        /**
         * Play a local audio file (from bundled assets)
         */
        playLocalAudio(url, playbackRate = 1) {
          return new Promise((resolve) => {
            try {
              const audio = new Audio(url);
              audio.playbackRate = playbackRate;
              audio.onended = () => resolve();
              audio.onerror = (e) => {
                console.warn("[TTS] Local audio error:", url, e);
                resolve();
              };
              audio.play().catch((e) => {
                console.warn("[TTS] Auto-play prevented:", e);
                resolve();
              });
            } catch (err) {
              resolve();
            }
          });
        }
      };
      translatorService = new TranslatorService();
    }
  });

  // js/services/broadcastService.js
  var BROADCAST_LOG_KEY, MAX_CONTINUOUS_MS, BroadcastService, broadcastService;
  var init_broadcastService = __esm({
    "js/services/broadcastService.js"() {
      init_translatorService();
      init_settingsService();
      BROADCAST_LOG_KEY = "monglink.broadcasts.v1";
      MAX_CONTINUOUS_MS = 30 * 60 * 1e3;
      BroadcastService = class {
        constructor() {
          this.isPlaying = false;
          this.isPaused = false;
          this.currentSentence = null;
          this.repeatCount = 3;
          this.gapSeconds = 5;
          this.speechRate = 0.85;
          this.currentIteration = 0;
          this.countdown = 0;
          this.isSpeaking = false;
          this.timerId = null;
          this.countdownInterval = null;
          this.continuousTimerId = null;
          this.wakeLock = null;
          this.playSession = 0;
          this.listeners = /* @__PURE__ */ new Set();
          this.history = this.loadHistory();
          document.addEventListener("visibilitychange", () => {
            if (document.visibilityState === "visible" && this.isPlaying && settingsService.getSettings().keepScreenOn) {
              this.acquireWakeLock();
            }
          });
        }
        loadHistory() {
          try {
            const saved = localStorage.getItem(BROADCAST_LOG_KEY);
            if (saved) return JSON.parse(saved);
          } catch (e) {
          }
          return [];
        }
        saveHistory(item) {
          this.history.unshift(item);
          if (this.history.length > 10) this.history.pop();
          try {
            localStorage.setItem(BROADCAST_LOG_KEY, JSON.stringify(this.history));
          } catch (e) {
          }
        }
        clearHistory() {
          this.history = [];
          try {
            localStorage.removeItem(BROADCAST_LOG_KEY);
          } catch (e) {
          }
          this.notify();
        }
        subscribe(listener) {
          this.listeners.add(listener);
          return () => this.listeners.delete(listener);
        }
        notify() {
          const state = this.getState();
          for (const fn of this.listeners) {
            try {
              fn(state);
            } catch (e) {
            }
          }
        }
        getState() {
          return {
            isPlaying: this.isPlaying,
            isSpeaking: this.isSpeaking,
            currentSentence: this.currentSentence,
            repeatCount: this.repeatCount,
            gapSeconds: this.gapSeconds,
            speechRate: this.speechRate,
            currentIteration: this.currentIteration,
            countdown: this.countdown,
            history: this.history
          };
        }
        setSentence(sentence) {
          this.currentSentence = sentence;
          this.notify();
        }
        setRepeatCount(count) {
          this.repeatCount = count;
          this.notify();
        }
        setGapSeconds(sec) {
          this.gapSeconds = sec;
          this.notify();
        }
        setSpeechRate(rate) {
          this.speechRate = parseFloat(rate);
          this.notify();
        }
        async acquireWakeLock() {
          const settings = settingsService.getSettings();
          if (!settings.keepScreenOn || !this.isPlaying) return;
          if (window.AndroidLlama && typeof window.AndroidLlama.setKeepScreenOn === "function") {
            window.AndroidLlama.setKeepScreenOn(true);
          }
          if (this.wakeLock && !this.wakeLock.released) return;
          if (typeof navigator !== "undefined" && "wakeLock" in navigator && document.visibilityState === "visible") {
            try {
              const wakeLock = await navigator.wakeLock.request("screen");
              if (!this.isPlaying || !settingsService.getSettings().keepScreenOn) {
                await wakeLock.release();
                return;
              }
              this.wakeLock = wakeLock;
              wakeLock.addEventListener("release", () => {
                if (this.wakeLock === wakeLock) this.wakeLock = null;
              }, { once: true });
            } catch (err) {
              console.warn("Wake Lock request failed:", err);
            }
          }
        }
        async releaseWakeLock() {
          if (window.AndroidLlama && typeof window.AndroidLlama.setKeepScreenOn === "function") {
            window.AndroidLlama.setKeepScreenOn(false);
          }
          if (this.wakeLock) {
            try {
              await this.wakeLock.release();
              this.wakeLock = null;
            } catch (e) {
            }
          }
        }
        async start() {
          if (this.isPlaying) return;
          if (!this.currentSentence) return;
          if (this.currentSentence.verified === false) {
            throw new Error("UNVERIFIED_HMONG");
          }
          this.isPlaying = true;
          const session = ++this.playSession;
          this.currentIteration = 0;
          this.countdown = 0;
          await this.acquireWakeLock();
          if (!this.isPlaying || session !== this.playSession) return;
          if (this.repeatCount === -1) {
            this.continuousTimerId = setTimeout(() => {
              this.stop("TIMEOUT_30MIN");
            }, MAX_CONTINUOUS_MS);
          }
          this.notify();
          this.runLoop(session);
        }
        async runLoop(session = this.playSession) {
          if (!this.isPlaying || session !== this.playSession) return;
          this.currentIteration++;
          this.isSpeaking = true;
          this.countdown = 0;
          this.notify();
          try {
            await translatorService.speak(this.currentSentence.hmong, "hmn", this.currentSentence.vi, this.speechRate);
          } catch (e) {
            console.warn("TTS broadcast error:", e);
          }
          this.isSpeaking = false;
          this.notify();
          if (!this.isPlaying || session !== this.playSession) return;
          if (this.repeatCount !== -1 && this.currentIteration >= this.repeatCount) {
            this.finish();
            return;
          }
          this.countdown = this.gapSeconds;
          this.notify();
          this.countdownInterval = setInterval(() => {
            if (!this.isPlaying || session !== this.playSession) {
              clearInterval(this.countdownInterval);
              return;
            }
            this.countdown--;
            this.notify();
            if (this.countdown <= 0) {
              clearInterval(this.countdownInterval);
              this.countdownInterval = null;
              this.runLoop(session);
            }
          }, 1e3);
        }
        stop(reason = "MANUAL") {
          if (!this.isPlaying) return;
          this.isPlaying = false;
          this.playSession++;
          this.isSpeaking = false;
          this.countdown = 0;
          try {
            translatorService.stopSpeaking();
          } catch (e) {
            console.warn("L\u1ED7i d\u1EEBng \xE2m thanh khi stop broadcast:", e);
          }
          if (this.countdownInterval) {
            clearInterval(this.countdownInterval);
            this.countdownInterval = null;
          }
          if (this.continuousTimerId) {
            clearTimeout(this.continuousTimerId);
            this.continuousTimerId = null;
          }
          this.releaseWakeLock();
          if (this.currentSentence && this.currentIteration > 0) {
            this.saveHistory({
              id: "bc_log_" + Date.now(),
              sentenceVi: this.currentSentence.vi,
              sentenceHmong: this.currentSentence.hmong,
              playedTimes: this.currentIteration,
              time: (/* @__PURE__ */ new Date()).toLocaleTimeString("vi-VN", { hour: "2-digit", minute: "2-digit" }),
              reason
            });
          }
          this.notify();
        }
        finish() {
          this.stop("COMPLETED");
        }
      };
      broadcastService = new BroadcastService();
    }
  });

  // js/state.js
  var STORAGE_KEY, Store, store;
  var init_state = __esm({
    "js/state.js"() {
      init_settingsService();
      init_broadcastService();
      STORAGE_KEY = "monglink.history.v2";
      Store = class {
        constructor() {
          this.state = {
            currentTab: "chat",
            // 'chat' | 'dictionary' | 'broadcast' | 'settings'
            direction: "vi_to_hmong",
            // 'vi_to_hmong' | 'hmong_to_vi'
            messages: this.loadPersistedMessages(),
            recordingState: "idle",
            // 'idle' | 'recording' | 'processing' | 'error'
            dictionaryFilter: "all",
            query: "",
            settings: settingsService.getSettings(),
            broadcast: broadcastService.getState()
          };
          this.listeners = /* @__PURE__ */ new Set();
          broadcastService.subscribe((bState) => {
            this.setState({ broadcast: bState });
          });
        }
        loadPersistedMessages() {
          try {
            const saved = localStorage.getItem(STORAGE_KEY);
            if (saved) {
              return JSON.parse(saved);
            }
          } catch (e) {
            console.warn("Could not read from localStorage:", e);
          }
          return [
            {
              id: "msg_init",
              timestamp: "08:30",
              role: "officer",
              original: "Ch\xE0o b\xE0 con, ch\xFAng t\xF4i l\xE0 C\xF4ng an x\xE3 Nguy\u1EC5n Hu\u1EC7.",
              translation: "Nhox z\xF4ngx p\xEAx x\xEAnhv, p\xEAz zos c\xF4ng an x\xE3 Nguy\u1EC5n Hu\u1EC7.",
              isHmongTranslation: true,
              source: "corpus"
            }
          ];
        }
        persistMessages() {
          try {
            localStorage.setItem(STORAGE_KEY, JSON.stringify(this.state.messages));
          } catch (e) {
            console.warn("Could not save to localStorage:", e);
          }
        }
        getState() {
          return this.state;
        }
        setState(updates) {
          this.state = { ...this.state, ...updates };
          if ("messages" in updates) {
            this.persistMessages();
          }
          this.notify();
        }
        addMessage(msg) {
          const newMessages = [...this.state.messages, {
            id: "msg_" + Date.now() + "_" + Math.random().toString(36).substr(2, 4),
            timestamp: (/* @__PURE__ */ new Date()).toLocaleTimeString("vi-VN", { hour: "2-digit", minute: "2-digit" }),
            ...msg
          }];
          this.setState({ messages: newMessages });
        }
        clearMessages() {
          this.setState({ messages: [] });
          try {
            localStorage.removeItem(STORAGE_KEY);
          } catch (e) {
          }
        }
        subscribe(listener) {
          this.listeners.add(listener);
          return () => this.listeners.delete(listener);
        }
        notify() {
          for (const listener of this.listeners) {
            try {
              listener(this.state);
            } catch (err) {
              console.error("Error in state listener:", err);
            }
          }
        }
      };
      store = new Store();
    }
  });

  // js/services/audioRecorder.js
  function writeString(view, offset, string) {
    for (let i = 0; i < string.length; i++) {
      view.setUint8(offset + i, string.charCodeAt(i));
    }
  }
  function resampleAudio(audioBuffer, fromSampleRate, toSampleRate = 16e3) {
    if (fromSampleRate === toSampleRate) return audioBuffer;
    const ratio = fromSampleRate / toSampleRate;
    const newLength = Math.round(audioBuffer.length / ratio);
    const result = new Float32Array(newLength);
    for (let i = 0; i < newLength; i++) {
      const originalIndex = i * ratio;
      const index1 = Math.floor(originalIndex);
      const index2 = Math.min(index1 + 1, audioBuffer.length - 1);
      const weight = originalIndex - index1;
      result[i] = audioBuffer[index1] * (1 - weight) + audioBuffer[index2] * weight;
    }
    return result;
  }
  function encodeWavBlob(samples, sampleRate = 16e3) {
    const buffer = new ArrayBuffer(44 + samples.length * 2);
    const view = new DataView(buffer);
    writeString(view, 0, "RIFF");
    view.setUint32(4, 36 + samples.length * 2, true);
    writeString(view, 8, "WAVE");
    writeString(view, 12, "fmt ");
    view.setUint32(16, 16, true);
    view.setUint16(20, 1, true);
    view.setUint16(22, 1, true);
    view.setUint32(24, sampleRate, true);
    view.setUint32(28, sampleRate * 2, true);
    view.setUint16(32, 2, true);
    view.setUint16(34, 16, true);
    writeString(view, 36, "data");
    view.setUint32(40, samples.length * 2, true);
    let offset = 44;
    for (let i = 0; i < samples.length; i++) {
      const s = Math.max(-1, Math.min(1, samples[i]));
      view.setInt16(offset, s < 0 ? s * 32768 : s * 32767, true);
      offset += 2;
    }
    return new Blob([view], { type: "audio/wav" });
  }
  var AudioRecorder, audioRecorder;
  var init_audioRecorder = __esm({
    "js/services/audioRecorder.js"() {
      init_settingsService();
      AudioRecorder = class {
        constructor() {
          this.mediaStream = null;
          this.audioContext = null;
          this.analyser = null;
          this.sourceNode = null;
          this.processorNode = null;
          this.silenceGain = null;
          this.animationFrameId = null;
          this.isRecording = false;
          this.pcmChunks = [];
          this.startPromise = null;
          this.startTime = 0;
          this.hasSpoken = false;
          this.lastSpeechTime = 0;
          this.onAutoStopCallback = null;
        }
        triggerHaptic() {
          if (!settingsService.getSettings().haptics) return;
          if (typeof navigator !== "undefined" && "vibrate" in navigator) {
            try {
              navigator.vibrate(30);
            } catch (e) {
            }
          }
        }
        cleanupStream() {
          if (this.mediaStream) {
            try {
              this.mediaStream.getTracks().forEach((t) => t.stop());
            } catch (e) {
            }
            this.mediaStream = null;
          }
        }
        cleanupNodes() {
          if (this.sourceNode) {
            try {
              this.sourceNode.disconnect();
            } catch (e) {
            }
            this.sourceNode = null;
          }
          if (this.processorNode) {
            try {
              this.processorNode.disconnect();
            } catch (e) {
            }
            this.processorNode = null;
          }
          if (this.silenceGain) {
            try {
              this.silenceGain.disconnect();
            } catch (e) {
            }
            this.silenceGain = null;
          }
          if (this.analyser) {
            try {
              this.analyser.disconnect();
            } catch (e) {
            }
            this.analyser = null;
          }
        }
        async start(onDataCallback, onAutoStop = null) {
          if (this.isRecording) return this.startPromise;
          this.isRecording = true;
          this.pcmChunks = [];
          this.startTime = Date.now();
          this.hasSpoken = false;
          this.lastSpeechTime = Date.now();
          this.onAutoStopCallback = onAutoStop;
          this.triggerHaptic();
          this.startPromise = (async () => {
            try {
              if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
                console.warn("[AudioRecorder] getUserMedia is not supported");
                this.isRecording = false;
                return false;
              }
              this.mediaStream = await navigator.mediaDevices.getUserMedia({
                audio: {
                  echoCancellation: true,
                  noiseSuppression: true,
                  autoGainControl: true
                }
              });
              if (!this.isRecording) {
                this.cleanupStream();
                return false;
              }
              const AudioCtx = window.AudioContext || window.webkitAudioContext;
              this.audioContext = new AudioCtx();
              if (this.audioContext.state === "suspended") {
                await this.audioContext.resume();
              }
              this.analyser = this.audioContext.createAnalyser();
              this.analyser.fftSize = 64;
              this.sourceNode = this.audioContext.createMediaStreamSource(this.mediaStream);
              this.sourceNode.connect(this.analyser);
              this.processorNode = this.audioContext.createScriptProcessor(4096, 1, 1);
              this.processorNode.onaudioprocess = (e) => {
                if (!this.isRecording) return;
                const input = e.inputBuffer.getChannelData(0);
                this.pcmChunks.push(new Float32Array(input));
                let sum = 0;
                for (let i = 0; i < input.length; i++) {
                  sum += input[i] * input[i];
                }
                const rms = Math.sqrt(sum / input.length);
                const now = Date.now();
                if (rms > 0.018) {
                  this.hasSpoken = true;
                  this.lastSpeechTime = now;
                } else if (this.hasSpoken && now - this.lastSpeechTime > 1200) {
                  if (this.onAutoStopCallback && this.isRecording) {
                    console.log("[VAD] Ph\xE1t hi\u1EC7n ng\u01B0ng n\xF3i (1.2s im l\u1EB7ng), t\u1EF1 \u0111\u1ED9ng g\u1EEDi d\u1ECBch!");
                    const cb = this.onAutoStopCallback;
                    this.onAutoStopCallback = null;
                    cb();
                  }
                }
              };
              this.silenceGain = this.audioContext.createGain();
              this.silenceGain.gain.value = 0;
              this.sourceNode.connect(this.processorNode);
              this.processorNode.connect(this.silenceGain);
              this.silenceGain.connect(this.audioContext.destination);
              const bufferLength = this.analyser.frequencyBinCount;
              const dataArray = new Uint8Array(bufferLength);
              const sample = () => {
                if (!this.isRecording) return;
                this.analyser.getByteFrequencyData(dataArray);
                if (onDataCallback) {
                  onDataCallback(dataArray);
                }
                this.animationFrameId = requestAnimationFrame(sample);
              };
              sample();
              console.log("[*] AudioRecorder: \u0110ang thu \xE2m microphone th\u1EADt, AudioContext SR =", this.audioContext.sampleRate);
              return true;
            } catch (err) {
              console.warn("Microphone permission denied or unavailable:", err);
              this.isRecording = false;
              this.cleanupNodes();
              this.cleanupStream();
              return false;
            }
          })();
          return this.startPromise;
        }
        async cancel() {
          if (!this.isRecording) return;
          this.isRecording = false;
          this.onAutoStopCallback = null;
          this.triggerHaptic();
          if (this.startPromise) {
            try {
              await this.startPromise;
            } catch (e) {
            }
            this.startPromise = null;
          }
          if (this.animationFrameId) {
            cancelAnimationFrame(this.animationFrameId);
            this.animationFrameId = null;
          }
          this.cleanupNodes();
          if (this.audioContext && this.audioContext.state !== "closed") {
            try {
              await this.audioContext.close();
            } catch (e) {
            }
            this.audioContext = null;
          }
          this.cleanupStream();
          this.pcmChunks = [];
        }
        async stop() {
          if (!this.isRecording) return null;
          this.isRecording = false;
          this.onAutoStopCallback = null;
          this.triggerHaptic();
          if (this.startPromise) {
            try {
              await this.startPromise;
            } catch (e) {
            }
            this.startPromise = null;
          }
          const elapsed = Date.now() - this.startTime;
          if (elapsed < 350) {
            await new Promise((r) => setTimeout(r, 350 - elapsed));
          }
          if (this.animationFrameId) {
            cancelAnimationFrame(this.animationFrameId);
            this.animationFrameId = null;
          }
          this.cleanupNodes();
          const currentSampleRate = this.audioContext ? this.audioContext.sampleRate : 44100;
          if (this.audioContext && this.audioContext.state !== "closed") {
            try {
              await this.audioContext.close();
            } catch (e) {
            }
            this.audioContext = null;
          }
          this.cleanupStream();
          if (this.pcmChunks.length === 0) {
            console.warn("[!] AudioRecorder: Kh\xF4ng thu nh\u1EADn \u0111\u01B0\u1EE3c m\u1EABu \xE2m thanh n\xE0o");
            return null;
          }
          let totalSamples = 0;
          for (let c of this.pcmChunks) {
            totalSamples += c.length;
          }
          if (totalSamples < 1200) {
            console.warn("[!] AudioRecorder: D\u1EEF li\u1EC7u \xE2m thanh qu\xE1 ng\u1EAFn (< 1200 samples)");
            return null;
          }
          const fullBuffer = new Float32Array(totalSamples);
          let offset = 0;
          for (let c of this.pcmChunks) {
            fullBuffer.set(c, offset);
            offset += c.length;
          }
          console.log(`[*] AudioRecorder: Thu \u0111\u01B0\u1EE3c ${fullBuffer.length} samples (${(fullBuffer.length / currentSampleRate).toFixed(2)}s)`);
          const resampled = resampleAudio(fullBuffer, currentSampleRate, 16e3);
          const wavBlob = encodeWavBlob(resampled, 16e3);
          console.log(`[\u2713] AudioRecorder: T\u1EA1o WAV Blob 16kHz mono th\xE0nh c\xF4ng (${wavBlob.size} bytes)`);
          return wavBlob;
        }
      };
      audioRecorder = new AudioRecorder();
    }
  });

  // js/services/webSpeechService.js
  var WebSpeechService, webSpeechService;
  var init_webSpeechService = __esm({
    "js/services/webSpeechService.js"() {
      WebSpeechService = class {
        constructor() {
          const SpeechRec = typeof window !== "undefined" ? window.SpeechRecognition || window.webkitSpeechRecognition : null;
          this.isSupported = !!SpeechRec;
          this.recognition = null;
          this.currentTranscript = "";
          this.isListening = false;
          this.onResultCallback = null;
          this.onAutoStopCallback = null;
          this.resolvePromise = null;
          this.autoStopTimer = null;
        }
        start(lang = "vi-VN", onInterim = null, onAutoStop = null) {
          if (!this.isSupported) {
            console.warn("[WebSpeech] Tr\xECnh duy\u1EC7t kh\xF4ng h\u1ED7 tr\u1EE3 Web Speech API.");
            return false;
          }
          try {
            if (this.isListening && this.recognition) {
              try {
                this.recognition.abort();
              } catch (e) {
              }
            }
            if (this.autoStopTimer) {
              clearTimeout(this.autoStopTimer);
              this.autoStopTimer = null;
            }
            const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
            this.recognition = new SpeechRec();
            this.recognition.lang = lang;
            this.recognition.continuous = true;
            this.recognition.interimResults = true;
            this.recognition.maxAlternatives = 1;
            this.currentTranscript = "";
            this.isListening = true;
            this.onResultCallback = onInterim;
            this.onAutoStopCallback = onAutoStop;
            this.recognition.onresult = (event) => {
              let interim = "";
              let final = "";
              for (let i = 0; i < event.results.length; i++) {
                const transcript = event.results[i][0].transcript;
                if (event.results[i].isFinal) {
                  final += transcript + " ";
                } else {
                  interim += transcript;
                }
              }
              this.currentTranscript = (final + interim).trim();
              console.log("[WebSpeech] Transcript:", this.currentTranscript);
              const hasInterim = interim.length > 0 || !event.results[event.results.length - 1]?.isFinal;
              if (this.onResultCallback && this.currentTranscript) {
                this.onResultCallback(this.currentTranscript, hasInterim);
              }
              if (this.currentTranscript && this.currentTranscript.length > 0 && this.onAutoStopCallback) {
                if (this.autoStopTimer) clearTimeout(this.autoStopTimer);
                this.autoStopTimer = setTimeout(() => {
                  if (this.isListening && this.onAutoStopCallback) {
                    console.log("[WebSpeech VAD] Ph\xE1t hi\u1EC7n ng\u01B0ng n\xF3i (1.1s im l\u1EB7ng), t\u1EF1 \u0111\u1ED9ng g\u1EEDi d\u1ECBch!");
                    const cb = this.onAutoStopCallback;
                    this.onAutoStopCallback = null;
                    cb(this.currentTranscript);
                  }
                }, 1100);
              }
            };
            this.recognition.onerror = (event) => {
              console.warn("[WebSpeech] Recognition error:", event.error);
            };
            this.recognition.onend = () => {
              this.isListening = false;
              if (this.autoStopTimer) {
                clearTimeout(this.autoStopTimer);
                this.autoStopTimer = null;
              }
              if (this.resolvePromise) {
                const res = this.resolvePromise;
                this.resolvePromise = null;
                res(this.currentTranscript);
              }
            };
            this.recognition.start();
            console.log("[WebSpeech] \u0110ang l\u1EAFng nghe nh\u1EADn di\u1EC7n gi\u1ECDng n\xF3i Web API:", lang);
            return true;
          } catch (err) {
            console.warn("[WebSpeech] Kh\u1EDFi ch\u1EA1y th\u1EA5t b\u1EA1i:", err);
            this.isListening = false;
            return false;
          }
        }
        stop() {
          return new Promise((resolve) => {
            if (this.autoStopTimer) {
              clearTimeout(this.autoStopTimer);
              this.autoStopTimer = null;
            }
            if (!this.isListening || !this.recognition) {
              resolve(this.currentTranscript);
              return;
            }
            this.resolvePromise = resolve;
            try {
              this.recognition.stop();
            } catch (e) {
              resolve(this.currentTranscript);
            }
            setTimeout(() => {
              if (this.resolvePromise) {
                const res = this.resolvePromise;
                this.resolvePromise = null;
                res(this.currentTranscript);
              }
            }, 1e3);
          });
        }
      };
      webSpeechService = new WebSpeechService();
    }
  });

  // js/components/WaveformCanvas.js
  var WaveformCanvas;
  var init_WaveformCanvas = __esm({
    "js/components/WaveformCanvas.js"() {
      WaveformCanvas = class {
        constructor(canvasElement) {
          this.canvas = canvasElement;
          this.ctx = canvasElement.getContext("2d");
          this.barCount = 28;
          this.barWidth = 4;
          this.barGap = 4;
          this.tealColor = "#168C83";
          this.activeColor = "#2DD4BF";
          this.resize();
        }
        resize() {
          if (!this.canvas) return;
          const rect = this.canvas.getBoundingClientRect();
          const dpr = window.devicePixelRatio || 1;
          this.canvas.width = (rect.width || 320) * dpr;
          this.canvas.height = (rect.height || 38) * dpr;
          this.ctx.scale(dpr, dpr);
          this.logicalWidth = rect.width || 320;
          this.logicalHeight = rect.height || 38;
        }
        draw(freqData) {
          if (!this.ctx) return;
          this.ctx.clearRect(0, 0, this.logicalWidth, this.logicalHeight);
          const totalWidth = this.barCount * (this.barWidth + this.barGap);
          const startX = Math.max(0, (this.logicalWidth - totalWidth) / 2);
          const centerY = this.logicalHeight / 2;
          const dataLen = freqData ? freqData.length : 0;
          const step = Math.max(1, Math.floor(dataLen / this.barCount));
          for (let i = 0; i < this.barCount; i++) {
            let val = 0;
            if (dataLen > 0) {
              val = freqData[i * step] || 0;
            }
            const normalized = val / 255;
            const barHeight = Math.max(4, normalized * (this.logicalHeight - 6));
            const x = startX + i * (this.barWidth + this.barGap);
            const y = centerY - barHeight / 2;
            this.ctx.fillStyle = normalized > 0.5 ? this.activeColor : this.tealColor;
            this.ctx.beginPath();
            if (this.ctx.roundRect) {
              this.ctx.roundRect(x, y, this.barWidth, barHeight, 2);
            } else {
              this.ctx.rect(x, y, this.barWidth, barHeight);
            }
            this.ctx.fill();
          }
        }
        clear() {
          if (!this.ctx) return;
          this.ctx.clearRect(0, 0, this.logicalWidth, this.logicalHeight);
        }
      };
    }
  });

  // js/components/Chips.js
  var QuickPhraseChips;
  var init_Chips = __esm({
    "js/components/Chips.js"() {
      init_strings();
      init_state();
      init_translatorService();
      QuickPhraseChips = class {
        constructor(containerElement) {
          this.container = containerElement;
          this.activeCategory = "chao_hoi";
          this.render();
        }
        render() {
          const categories = STRINGS.quickPhraseCategories || [
            { id: "chao_hoi", label: "Ch\xE0o h\u1ECFi", phrases: STRINGS.quickPhrases || [] }
          ];
          const currentCat = categories.find((c) => c.id === this.activeCategory) || categories[0] || { phrases: [] };
          this.container.className = "quick-chips-wrapper";
          this.container.innerHTML = `
      <div class="quick-chips-header">
        <span class="quick-chips-title">C\xC2U GIAO TI\u1EBEP NHANH</span>
      </div>
      <div class="quick-category-scroll" role="tablist" aria-label="Nh\xF3m t\xECnh hu\u1ED1ng nghi\u1EC7p v\u1EE5">
        ${categories.map((cat) => `
          <button class="chip-category-btn ${cat.id === this.activeCategory ? "active" : ""}" 
                  type="button" 
                  role="tab" 
                  aria-selected="${cat.id === this.activeCategory}" 
                  data-cat="${cat.id}">
            ${cat.label}
          </button>
        `).join("")}
      </div>
      <div class="quick-phrases-scroll" role="region" aria-label="M\u1EABu c\xE2u th\u01B0\u1EDDng d\xF9ng">
        ${(currentCat.phrases || []).map((phrase, idx) => `
          <button class="chip-quick-phrase" data-cat="${currentCat.id}" data-idx="${idx}" type="button" title="${phrase.vi}">
            ${phrase.vi}
          </button>
        `).join("")}
      </div>
    `;
          this.container.querySelectorAll(".chip-category-btn").forEach((btn) => {
            btn.addEventListener("click", () => {
              const catId = btn.dataset.cat;
              if (catId && catId !== this.activeCategory) {
                this.activeCategory = catId;
                this.render();
              }
            });
          });
          this.container.querySelectorAll(".chip-quick-phrase").forEach((btn) => {
            btn.addEventListener("click", () => {
              const catId = btn.dataset.cat;
              const idx = parseInt(btn.dataset.idx, 10);
              const categories2 = STRINGS.quickPhraseCategories || [];
              const cat = categories2.find((c) => c.id === catId);
              const item = cat?.phrases?.[idx] || STRINGS.quickPhrases?.[idx];
              if (!item) return;
              store.addMessage({
                role: "officer",
                original: item.vi,
                translation: item.hmong,
                isHmongTranslation: true,
                source: "corpus"
              });
              translatorService.speak(item.hmong, "hmn", item.vi);
              const drawer = document.getElementById("quick-chips-drawer");
              const btnToggle = document.getElementById("btn-toggle-chips");
              if (drawer) drawer.classList.add("collapsed");
              if (btnToggle) btnToggle.classList.remove("active");
            });
          });
        }
      };
    }
  });

  // js/components/ChatTab.js
  var ChatTab;
  var init_ChatTab = __esm({
    "js/components/ChatTab.js"() {
      init_strings();
      init_state();
      init_translatorService();
      init_audioRecorder();
      init_broadcastService();
      init_webSpeechService();
      init_WaveformCanvas();
      init_Chips();
      ChatTab = class {
        constructor(containerElement) {
          this.container = containerElement;
          this.waveformCanvas = null;
          this.quickChips = null;
          this.pressStartTime = 0;
          this.isHolding = false;
          this.dockMode = "collapsed";
          this.isChipsOpen = false;
          this.renderShell();
          this.bindEvents();
          this.renderMessages(store.getState().messages);
          store.subscribe((state) => {
            this.updateDirectionUI(state.direction);
            this.renderMessages(state.messages);
            this.updateRecordingUI(state.recordingState);
          });
          window.addEventListener("speechState", (e) => {
            if (e.detail?.state === "listening") {
              store.setState({ recordingState: "recording" });
            } else if (e.detail?.state === "processing") {
              store.setState({ recordingState: "processing" });
            }
          });
          window.addEventListener("speechPartialResult", (e) => {
            const partial = e.detail?.text;
            if (partial && partial.trim().length > 0) {
              this.updateStreamingSpoken(partial.trim(), true);
            }
          });
          window.addEventListener("speechResult", async (e) => {
            const recognizedText = e.detail?.text;
            if (recognizedText && recognizedText.trim().length > 0) {
              store.setState({ recordingState: "processing" });
              await this.handleRecognizedVoice(recognizedText.trim());
            } else {
              this.removeStreamingBubble();
              store.setState({ recordingState: "idle" });
              this.setDockMode("collapsed");
            }
          });
          window.addEventListener("speechError", (e) => {
            console.warn("Native speech recognition error:", e.detail?.error);
            store.setState({ recordingState: "error" });
            setTimeout(() => {
              store.setState({ recordingState: "idle" });
              this.setDockMode("collapsed");
            }, 2e3);
          });
          if (typeof window.AndroidLlama !== "undefined") {
            const checkAiInterval = setInterval(() => {
              if (typeof window.AndroidLlama.isAiReady === "function" && window.AndroidLlama.isAiReady()) {
                clearInterval(checkAiInterval);
                const label = this.container.querySelector("#mic-status-label");
                if (label && store.getState().recordingState === "idle") {
                  label.textContent = STRINGS.recording.idle;
                }
              }
            }, 800);
          }
        }
        renderShell() {
          this.container.innerHTML = `
      <!-- a) Direction Switch Bar -->
      <section class="direction-bar" aria-label="B\u1ED9 ch\u1ECDn chi\u1EC1u phi\xEAn d\u1ECBch">
        <div class="direction-control" role="group" aria-label="Chi\u1EC1u ng\xF4n ng\u1EEF">
          <button class="dir-btn active" id="btn-dir-vi" type="button" aria-pressed="true">
            ${STRINGS.direction.viToHmong}
          </button>
          <button class="dir-btn" id="btn-dir-hmong" type="button" aria-pressed="false">
            ${STRINGS.direction.hmongToVi}
          </button>
        </div>
      </section>

      <!-- b) Scrollable Chat Messages Area -->
      <main class="chat-scroll-area" id="chat-scroll-area" role="log" aria-live="polite">
        <!-- Messages rendered dynamically -->
      </main>

      <!-- c) Quick Phrase Chips Deck (Collapsible Drawer) -->
      <div id="quick-chips-drawer" class="quick-chips-drawer collapsed">
        <div id="quick-chips-slot"></div>
      </div>

      <!-- d) Unified Collapsible Conversation Dock -->
      <section class="conversation-dock mode-collapsed" id="conversation-dock" aria-label="Khu v\u1EF1c nh\u1EADp v\xE0 thu \xE2m \u0111\xE0m tho\u1EA1i">
        
        <!-- 1. COLLAPSED BAR (IDLE STATE: Compact ~52px) -->
        <div class="dock-bar-collapsed" id="dock-bar-collapsed">
          <button type="button" class="btn-dock-quick" id="btn-toggle-chips" title="M\u1EDF danh s\xE1ch m\u1EABu c\xE2u nghi\u1EC7p v\u1EE5 nhanh" aria-label="M\u1EABu c\xE2u">
            <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
              <path d="M9 18h6m-3-3v3M12 2a7 7 0 0 0-4.5 12.4c.7.6 1.5 1.6 1.5 2.6h6c0-1 .8-2 1.5-2.6A7 7 0 0 0 12 2z"/>
            </svg>
            <span class="dock-btn-label">M\u1EABu c\xE2u</span>
          </button>

          <div class="dock-input-trigger" id="dock-input-trigger" role="button" tabindex="0" title="Ch\u1EA1m \u0111\u1EC3 nh\u1EADp c\xE2u v\u0103n b\u1EA3n">
            <svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor" aria-hidden="true">
              <path d="M3 17.25V21h3.75L17.81 9.94l-3.75-3.75L3 17.25zM20.71 7.04c.39-.39.39-1.02 0-1.41l-2.34-2.34c-.39-.39-1.02-.39-1.41 0l-1.83 1.83 3.75 3.75 1.83-1.83z"/>
            </svg>
            <span class="dock-trigger-text">Nh\u1EADp c\xE2u c\u1EA7n d\u1ECBch...</span>
          </div>

          <button type="button" class="btn-dock-mic" id="btn-dock-mic" title="Ch\u1EA1m \u0111\u1EC3 n\xF3i - T\u1EF1 \u0111\u1ED9ng d\u1ECBch khi ng\u01B0ng n\xF3i" aria-label="N\xF3i">
            <svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true">
              <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3z"/>
              <path d="M17 11c0 2.76-2.24 5-5 5s-5-2.24-5-5H5c0 3.53 2.61 6.43 6 6.92V21h2v-3.08c3.39-.49 6-3.39 6-6.92h-2z"/>
            </svg>
            <span class="dock-btn-label">N\xF3i</span>
          </button>
        </div>

        <!-- 2. EXPANDED TYPING FORM (TYPING STATE) -->
        <form class="dock-form-typing" id="chat-input-form" aria-label="Nh\u1EADp c\xE2u h\u1ED9i tho\u1EA1i">
          <button type="button" class="btn-dock-collapse" id="btn-collapse-typing" title="Thu g\u1ECDn" aria-label="Thu g\u1ECDn \xF4 nh\u1EADp">
            <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true">
              <path d="M6 9l6 6 6-6"/>
            </svg>
          </button>
          
          <input type="text" id="chat-text-input" class="chat-text-field" placeholder="Nh\u1EADp c\xE2u ti\u1EBFng Vi\u1EC7t ho\u1EB7c Hmoob \u0111\u1EC3 d\u1ECBch..." autocomplete="off">
          
          <button type="submit" id="btn-chat-send" class="btn-send-chat" aria-label="G\u1EEDi v\xE0 D\u1ECBch">
            <svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true">
              <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/>
            </svg>
          </button>

          <button type="button" class="btn-switch-to-mic" id="btn-switch-to-mic" title="Chuy\u1EC3n sang ghi \xE2m">
            <svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor" aria-hidden="true">
              <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3z"/>
              <path d="M17 11c0 2.76-2.24 5-5 5s-5-2.24-5-5H5c0 3.53 2.61 6.43 6 6.92V21h2v-3.08c3.39-.49 6-3.39 6-6.92h-2z"/>
            </svg>
          </button>
        </form>

        <!-- 3. EXPANDED RECORDING ZONE (REAL-TIME VOICE STATE) -->
        <div class="dock-zone-recording" id="dock-zone-recording" aria-label="Khu v\u1EF1c thu \xE2m \u0111\xE0m tho\u1EA1i">
          <!-- Live Audio Waveform Canvas -->
          <div class="dock-waveform-wrap" id="waveform-wrap">
            <canvas id="waveform-canvas"></canvas>
          </div>

          <!-- Status row -->
          <div class="dock-mic-status-row">
            <span class="live-rec-dot" aria-hidden="true"></span>
            <span class="mic-helper-text" id="mic-status-label" role="status">
              \u0110ang l\u1EAFng nghe... T\u1EF1 \u0111\u1ED9ng g\u1EEDi khi b\u1EA1n d\u1EEBng n\xF3i
            </span>
          </div>

          <!-- Main Recording Action Bar -->
          <div class="dock-recording-actions">
            <!-- Cancel Button -->
            <button type="button" class="btn-rec-action btn-rec-cancel" id="btn-cancel-recording" title="H\u1EE7y thu \xE2m" aria-label="H\u1EE7y thu \xE2m">
              <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true">
                <line x1="18" y1="6" x2="6" y2="18"></line>
                <line x1="6" y1="6" x2="18" y2="18"></line>
              </svg>
              <span>H\u1EE7y</span>
            </button>

            <!-- Big Central Pulsing Mic (Tap to stop early if desired) -->
            <div class="mic-btn-wrapper">
              <button class="btn-central-mic recording" id="btn-main-mic" type="button"
                aria-label="D\u1EEBng s\u1EDBm v\xE0 D\u1ECBch"
                title="Ch\u1EA1m \u0111\u1EC3 d\u1EEBng s\u1EDBm (ho\u1EB7c ch\u1EC9 c\u1EA7n d\u1EEBng n\xF3i \u0111\u1EC3 t\u1EF1 \u0111\u1ED9ng g\u1EEDi)">
                <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
                  <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3z"/>
                  <path d="M17 11c0 2.76-2.24 5-5 5s-5-2.24-5-5H5c0 3.53 2.61 6.43 6 6.92V21h2v-3.08c3.39-.49 6-3.39 6-6.92h-2z"/>
                </svg>
              </button>
            </div>
          </div>

          <div class="dock-rec-hint">H\u1EC7 th\u1ED1ng s\u1EBD t\u1EF1 \u0111\u1ED9ng g\u1EEDi d\u1ECBch khi b\u1EA1n ng\u01B0ng n\xF3i (~1 gi\xE2y)</div>
        </div>

      </section>
    `;
          const canvasEl = this.container.querySelector("#waveform-canvas");
          this.waveformCanvas = new WaveformCanvas(canvasEl);
          const chipsSlot = this.container.querySelector("#quick-chips-slot");
          this.quickChips = new QuickPhraseChips(chipsSlot);
        }
        setDockMode(mode) {
          this.dockMode = mode;
          const dock = this.container.querySelector("#conversation-dock");
          if (!dock) return;
          dock.classList.remove("mode-collapsed", "mode-typing", "mode-recording");
          dock.classList.add(`mode-${mode}`);
          if (mode === "typing") {
            const textInput = this.container.querySelector("#chat-text-input");
            if (textInput) {
              setTimeout(() => textInput.focus(), 60);
            }
          } else if (mode === "recording") {
            const label = this.container.querySelector("#mic-status-label");
            if (label) label.textContent = "\u0110ang l\u1EAFng nghe... T\u1EF1 \u0111\u1ED9ng g\u1EEDi khi b\u1EA1n d\u1EEBng n\xF3i";
          } else {
            const textInput = this.container.querySelector("#chat-text-input");
            if (textInput) textInput.blur();
          }
        }
        toggleChipsDrawer(force) {
          const drawer = this.container.querySelector("#quick-chips-drawer");
          const btnChips = this.container.querySelector("#btn-toggle-chips");
          if (!drawer) return;
          if (typeof force === "boolean") {
            this.isChipsOpen = force;
          } else {
            this.isChipsOpen = !this.isChipsOpen;
          }
          drawer.classList.toggle("collapsed", !this.isChipsOpen);
          if (btnChips) {
            btnChips.classList.toggle("active", this.isChipsOpen);
          }
        }
        bindEvents() {
          const btnVi = this.container.querySelector("#btn-dir-vi");
          const btnHmong = this.container.querySelector("#btn-dir-hmong");
          const btnToggleChips = this.container.querySelector("#btn-toggle-chips");
          const inputTrigger = this.container.querySelector("#dock-input-trigger");
          const btnCollapseTyping = this.container.querySelector("#btn-collapse-typing");
          const btnSwitchToMic = this.container.querySelector("#btn-switch-to-mic");
          const btnDockMic = this.container.querySelector("#btn-dock-mic");
          const btnMainMic = this.container.querySelector("#btn-main-mic");
          const btnCancelRecording = this.container.querySelector("#btn-cancel-recording");
          btnVi.addEventListener("click", () => {
            store.setState({ direction: "vi_to_hmong" });
          });
          btnHmong.addEventListener("click", () => {
            store.setState({ direction: "hmong_to_vi" });
          });
          if (btnToggleChips) {
            btnToggleChips.addEventListener("click", () => {
              this.toggleChipsDrawer();
            });
          }
          if (inputTrigger) {
            inputTrigger.addEventListener("click", () => {
              this.setDockMode("typing");
            });
            inputTrigger.addEventListener("keydown", (e) => {
              if (e.key === "Enter" || e.key === " ") {
                e.preventDefault();
                this.setDockMode("typing");
              }
            });
          }
          if (btnCollapseTyping) {
            btnCollapseTyping.addEventListener("click", () => {
              this.setDockMode("collapsed");
            });
          }
          if (btnSwitchToMic) {
            btnSwitchToMic.addEventListener("click", () => {
              this.startRecordingProcess();
            });
          }
          if (btnDockMic) {
            btnDockMic.addEventListener("click", (e) => {
              e.preventDefault();
              this.startRecordingProcess();
            });
          }
          if (btnMainMic) {
            btnMainMic.addEventListener("click", (e) => {
              e.preventDefault();
              this.stopRecordingProcess();
            });
          }
          if (btnCancelRecording) {
            btnCancelRecording.addEventListener("click", (e) => {
              e.preventDefault();
              this.cancelRecordingProcess();
            });
          }
          if (btnMainMic) {
            btnMainMic.addEventListener("keydown", (e) => {
              if (e.code === "Space" || e.key === " ") {
                e.preventDefault();
                this.stopRecordingProcess();
              }
            });
          }
          const inputForm = this.container.querySelector("#chat-input-form");
          const textInput = this.container.querySelector("#chat-text-input");
          if (inputForm && textInput) {
            inputForm.addEventListener("submit", (e) => {
              e.preventDefault();
              const text = textInput.value;
              textInput.value = "";
              this.setDockMode("collapsed");
              this.processTextInput(text);
            });
          }
        }
        createStreamingBubble(role, isOfficer) {
          this.removeStreamingBubble();
          const chatScroll = this.container.querySelector("#chat-scroll-area");
          if (!chatScroll) return;
          const emptyState = chatScroll.querySelector(".empty-chat-state");
          if (emptyState) {
            emptyState.classList.add("hidden");
          }
          const roleLabel = isOfficer ? STRINGS.direction.roleOfficer : STRINGS.direction.roleVillager;
          const isHmongTranslation = store.getState().direction === "vi_to_hmong";
          const transColorClass = isHmongTranslation ? "is-hmong" : "is-vi";
          const row = document.createElement("article");
          row.className = `chat-row ${role} streaming-row`;
          row.id = "streaming-chat-row";
          row.innerHTML = `
      <div class="bubble streaming">
        <div class="bubble-head">
          <span class="bubble-role-tag">${roleLabel}</span>
          <div class="streaming-live-badge" id="streaming-live-badge">
            <span class="streaming-pulse-dot"></span>
            <span class="streaming-badge-text">\u0110ang l\u1EAFng nghe...</span>
          </div>
        </div>

        <!-- Spoken input: begins as interim muted gray text with blinking cursor -->
        <div class="bubble-original interim-text" id="streaming-original-text">
          <span class="stream-content">\u0110ang l\u1EAFng nghe ti\u1EBFng n\xF3i...</span><span class="streaming-cursor"></span>
        </div>

        <!-- Target translation: streams token-by-token at phone inference speed -->
        <div class="bubble-translation ${transColorClass} streaming-trans-text hidden" id="streaming-trans-text">
          <span class="stream-trans-content"></span><span class="streaming-cursor"></span>
        </div>

        <div class="bubble-actions-row">
          <span class="bubble-footer-meta" id="streaming-meta">Th\u1EDDi gian th\u1EF1c</span>
        </div>
      </div>
    `;
          chatScroll.appendChild(row);
          chatScroll.scrollTop = chatScroll.scrollHeight;
        }
        updateStreamingSpoken(text, isInterim = true) {
          const origEl = this.container.querySelector("#streaming-original-text");
          if (!origEl) return;
          const contentEl = origEl.querySelector(".stream-content");
          if (contentEl && text) {
            contentEl.textContent = text;
          }
          if (isInterim) {
            origEl.classList.remove("final-text");
            origEl.classList.add("interim-text");
            if (!origEl.querySelector(".streaming-cursor")) {
              const cursor = document.createElement("span");
              cursor.className = "streaming-cursor";
              origEl.appendChild(cursor);
            }
          } else {
            origEl.classList.remove("interim-text");
            origEl.classList.add("final-text");
            const cursor = origEl.querySelector(".streaming-cursor");
            if (cursor) cursor.remove();
          }
          const chatScroll = this.container.querySelector("#chat-scroll-area");
          if (chatScroll) {
            chatScroll.scrollTop = chatScroll.scrollHeight;
          }
        }
        removeStreamingBubble() {
          const row = this.container.querySelector("#streaming-chat-row");
          if (row) {
            row.remove();
          }
          const chatScroll = this.container.querySelector("#chat-scroll-area");
          const messages = store.getState().messages;
          if (chatScroll && (!messages || messages.length === 0)) {
            const emptyState = chatScroll.querySelector(".empty-chat-state");
            if (emptyState) {
              emptyState.classList.remove("hidden");
            }
          }
        }
        async processTextInput(text) {
          const cleanText = (text || "").trim();
          if (!cleanText) return;
          store.setState({ recordingState: "processing" });
          const direction = store.getState().direction;
          const role = direction === "vi_to_hmong" ? "officer" : "villager";
          const isOfficer = role === "officer";
          this.createStreamingBubble(role, isOfficer);
          this.updateStreamingSpoken(cleanText, false);
          const badge = this.container.querySelector("#streaming-live-badge");
          if (badge) {
            badge.innerHTML = `<span class="streaming-pulse-dot"></span><span class="streaming-badge-text">\u0110ang d\u1ECBch AI...</span>`;
          }
          const transEl = this.container.querySelector("#streaming-trans-text");
          if (transEl) {
            transEl.classList.remove("hidden");
            transEl.innerHTML = `<span class="stream-trans-content"></span><span class="streaming-cursor"></span>`;
          }
          const chatScroll = this.container.querySelector("#chat-scroll-area");
          if (chatScroll) chatScroll.scrollTop = chatScroll.scrollHeight;
          try {
            await translatorService.translateStream(cleanText, direction, {
              onToken: (_token, currentFull) => {
                if (transEl) {
                  const contentEl = transEl.querySelector(".stream-trans-content");
                  if (contentEl) contentEl.textContent = currentFull;
                  if (chatScroll) chatScroll.scrollTop = chatScroll.scrollHeight;
                }
              },
              onComplete: (res) => {
                this.removeStreamingBubble();
                store.addMessage({
                  role,
                  original: res.original,
                  translation: res.translation,
                  errorMessage: res.errorMessage,
                  isHmongTranslation: res.isHmongTranslation,
                  source: res.source
                });
                translatorService.speak(res.translation, res.isHmongTranslation ? "hmn" : "vi-VN", cleanText);
                store.setState({ recordingState: "idle" });
                this.setDockMode("collapsed");
              },
              onError: (errRes) => {
                this.removeStreamingBubble();
                store.addMessage(errRes);
                store.setState({ recordingState: "idle" });
                this.setDockMode("collapsed");
              }
            });
          } catch (err) {
            console.error("Translation stream error:", err);
            this.removeStreamingBubble();
            store.setState({ recordingState: "error" });
            setTimeout(() => {
              store.setState({ recordingState: "idle" });
              this.setDockMode("collapsed");
            }, 2e3);
          }
        }
        async handleRecognizedVoice(recognizedText) {
          if (!recognizedText || recognizedText.trim().length === 0) {
            this.removeStreamingBubble();
            store.setState({ recordingState: "idle" });
            this.setDockMode("collapsed");
            return;
          }
          const cleanInput = recognizedText.trim();
          const direction = store.getState().direction;
          const role = direction === "vi_to_hmong" ? "officer" : "villager";
          const isOfficer = role === "officer";
          if (!this.container.querySelector("#streaming-chat-row")) {
            this.createStreamingBubble(role, isOfficer);
          }
          this.updateStreamingSpoken(cleanInput, false);
          const badge = this.container.querySelector("#streaming-live-badge");
          if (badge) {
            badge.innerHTML = `<span class="streaming-pulse-dot"></span><span class="streaming-badge-text">\u0110ang d\u1ECBch AI...</span>`;
          }
          const transEl = this.container.querySelector("#streaming-trans-text");
          if (transEl) {
            transEl.classList.remove("hidden");
            transEl.innerHTML = `<span class="stream-trans-content"></span><span class="streaming-cursor"></span>`;
          }
          const chatScroll = this.container.querySelector("#chat-scroll-area");
          if (chatScroll) chatScroll.scrollTop = chatScroll.scrollHeight;
          try {
            await translatorService.translateStream(cleanInput, direction, {
              onToken: (_token, currentFull) => {
                if (transEl) {
                  const contentEl = transEl.querySelector(".stream-trans-content");
                  if (contentEl) contentEl.textContent = currentFull;
                  if (chatScroll) chatScroll.scrollTop = chatScroll.scrollHeight;
                }
              },
              onComplete: (res) => {
                this.removeStreamingBubble();
                store.addMessage({
                  role,
                  original: res.original,
                  translation: res.translation,
                  errorMessage: res.errorMessage,
                  isHmongTranslation: res.isHmongTranslation,
                  source: res.source
                });
                translatorService.speak(res.translation, res.isHmongTranslation ? "hmn" : "vi-VN", cleanInput);
                store.setState({ recordingState: "idle" });
                this.setDockMode("collapsed");
              },
              onError: (errRes) => {
                this.removeStreamingBubble();
                store.addMessage(errRes);
                store.setState({ recordingState: "idle" });
                this.setDockMode("collapsed");
              }
            });
          } catch (err) {
            console.error("Translation stream error:", err);
            this.removeStreamingBubble();
            store.setState({ recordingState: "error" });
            setTimeout(() => {
              store.setState({ recordingState: "idle" });
              this.setDockMode("collapsed");
            }, 2e3);
          }
        }
        async startRecordingProcess() {
          if (store.getState().recordingState === "recording") return;
          if (broadcastService.getState().isPlaying) {
            broadcastService.stop("MIC_RECORDING");
          }
          this.setDockMode("recording");
          store.setState({ recordingState: "recording" });
          const isRealAndroid = typeof window.AndroidLlama !== "undefined" && !window.AndroidLlama._isWebMock;
          const direction = store.getState().direction;
          const role = direction === "vi_to_hmong" ? "officer" : "villager";
          const isOfficer = role === "officer";
          this.createStreamingBubble(role, isOfficer);
          this.usingWebSpeech = !isRealAndroid && webSpeechService.isSupported && direction === "vi_to_hmong";
          if (this.usingWebSpeech) {
            const lang = direction === "vi_to_hmong" ? "vi-VN" : "vi-VN";
            webSpeechService.start(
              lang,
              (interim, isInterim) => {
                const label = this.container.querySelector("#mic-status-label");
                if (label && interim) {
                  label.textContent = `\xF0\u0178\u2014\xA3\xEF\xB8\x8F "${interim}"`;
                }
                this.updateStreamingSpoken(interim, isInterim !== false);
              },
              () => {
                this.stopRecordingProcess();
              }
            );
          }
          const started = await audioRecorder.start(
            (freqData) => {
              if (this.waveformCanvas) {
                this.waveformCanvas.draw(freqData);
              }
            },
            () => {
              this.stopRecordingProcess();
            }
          );
          if (started === false && !webSpeechService.isListening) {
            console.warn("[!] Kh\xF4ng th\u1EC3 k\xEDch ho\u1EA1t microphone");
            store.setState({ recordingState: "error" });
            const label = this.container.querySelector("#mic-status-label");
            if (label) label.textContent = "L\u1ED7i truy c\u1EADp microphone";
            setTimeout(() => {
              store.setState({ recordingState: "idle" });
              this.setDockMode("collapsed");
            }, 2e3);
          }
        }
        async cancelRecordingProcess() {
          this.removeStreamingBubble();
          await audioRecorder.cancel();
          if (this.usingWebSpeech) {
            try {
              webSpeechService.stop();
            } catch (e) {
            }
          }
          if (this.waveformCanvas) {
            this.waveformCanvas.clear();
          }
          store.setState({ recordingState: "idle" });
          this.setDockMode("collapsed");
        }
        async stopRecordingProcess() {
          if (store.getState().recordingState !== "recording") return;
          store.setState({ recordingState: "processing" });
          const label = this.container.querySelector("#mic-status-label");
          if (label) {
            label.innerHTML = `<span class="spinner-icon"></span><span>\u0110ang d\u1ECBch c\xE2u n\xF3i...</span>`;
          }
          const isRealAndroid = typeof window.AndroidLlama !== "undefined" && !window.AndroidLlama._isWebMock;
          let webSpeechPromise = null;
          if (this.usingWebSpeech) {
            webSpeechPromise = webSpeechService.stop();
          }
          const audioBlob = await audioRecorder.stop();
          if (this.waveformCanvas) {
            this.waveformCanvas.clear();
          }
          try {
            const direction = store.getState().direction;
            let recognizedText = "";
            if (webSpeechPromise) {
              recognizedText = await webSpeechPromise;
            }
            if (!recognizedText || recognizedText.trim().length === 0) {
              recognizedText = await translatorService.transcribe(audioBlob, direction);
            }
            if (!recognizedText || recognizedText.trim().length === 0) {
              console.warn("[!] Kh\xF4ng nh\u1EADn di\u1EC7n \u0111\u01B0\u1EE3c \xE2m thanh t\u1EEB microphone");
              this.removeStreamingBubble();
              store.setState({ recordingState: "error" });
              if (label) {
                label.textContent = "Ch\u01B0a nghe th\u1EA5y ti\u1EBFng n\xF3i, vui l\xF2ng th\u1EED l\u1EA1i";
              }
              setTimeout(() => {
                store.setState({ recordingState: "idle" });
                this.setDockMode("collapsed");
              }, 1800);
              return;
            }
            await this.handleRecognizedVoice(recognizedText);
          } catch (err) {
            console.error("ASR / Translation error:", err);
            store.setState({ recordingState: "error" });
            setTimeout(() => {
              store.setState({ recordingState: "idle" });
              this.setDockMode("collapsed");
            }, 2e3);
          }
        }
        updateDirectionUI(direction) {
          const btnVi = this.container.querySelector("#btn-dir-vi");
          const btnHmong = this.container.querySelector("#btn-dir-hmong");
          const isVi = direction === "vi_to_hmong";
          if (btnVi) {
            btnVi.classList.toggle("active", isVi);
            btnVi.setAttribute("aria-pressed", isVi);
          }
          if (btnHmong) {
            btnHmong.classList.toggle("active", !isVi);
            btnHmong.setAttribute("aria-pressed", !isVi);
          }
        }
        updateRecordingUI(recordingState) {
          const label = this.container.querySelector("#mic-status-label");
          const micBtn = this.container.querySelector("#btn-main-mic");
          if (!label) return;
          label.className = "mic-helper-text";
          switch (recordingState) {
            case "recording":
              label.classList.add("recording");
              label.textContent = "\u0110ang l\u1EAFng nghe... T\u1EF1 \u0111\u1ED9ng g\u1EEDi khi b\u1EA1n d\u1EEBng n\xF3i";
              if (micBtn) micBtn.setAttribute("aria-label", STRINGS.recording.recording);
              break;
            case "processing":
              label.classList.add("processing");
              label.innerHTML = `<span class="spinner-icon"></span><span>${STRINGS.recording.processing}</span>`;
              if (micBtn) micBtn.setAttribute("aria-label", STRINGS.recording.processing);
              break;
            case "error":
              label.classList.add("error");
              label.textContent = STRINGS.recording.error;
              if (micBtn) micBtn.setAttribute("aria-label", STRINGS.recording.error);
              break;
            case "idle":
            default:
              const isAiStarting = typeof window.AndroidLlama !== "undefined" && typeof window.AndroidLlama.isAiReady === "function" && !window.AndroidLlama.isAiReady();
              label.textContent = isAiStarting ? "\u26A1 \u0110ang n\u1EA1p AI ngo\u1EA1i tuy\u1EBFn... (kho\u1EA3ng 2-3s)" : STRINGS.recording.idle;
              if (micBtn) micBtn.setAttribute("aria-label", STRINGS.recording.idle);
              break;
          }
        }
        renderMessages(messages) {
          const chatScroll = this.container.querySelector("#chat-scroll-area");
          if (!chatScroll) return;
          if (!messages || messages.length === 0) {
            chatScroll.innerHTML = `
        <div class="empty-chat-state">
          <svg class="empty-chat-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
            <line x1="9" y1="9" x2="15" y2="9"></line>
            <line x1="9" y1="13" x2="13" y2="13"></line>
          </svg>
          <div class="empty-chat-text">${STRINGS.chat.emptyDesc}</div>
        </div>
      `;
            return;
          }
          chatScroll.innerHTML = messages.map((m) => {
            const isOfficer = m.role === "officer";
            const roleLabel = isOfficer ? STRINGS.direction.roleOfficer : STRINGS.direction.roleVillager;
            const transColorClass = m.isHmongTranslation ? "is-hmong" : "is-vi";
            return `
        <article class="chat-row ${m.role}" data-id="${m.id}">
          <div class="bubble">
            <div class="bubble-head">
              <span class="bubble-role-tag">${roleLabel}</span>
              <div class="bubble-actions-group">
                <!-- Pin to Broadcast button -->
                ${m.isError ? "" : `<button class="btn-bubble-action btn-bubble-pin touch-target" data-vi="${this.escapeHtml(m.original)}" data-hmong="${this.escapeHtml(m.translation)}" title="${STRINGS.chat.pinToBroadcast}" aria-label="${STRINGS.chat.pinToBroadcast}">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                    <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon>
                    <path d="M15.54 8.46a5 5 0 0 1 0 7.07"></path>
                  </svg>
                </button>`}

                <!-- Speaker audio button -->
                ${m.isError ? "" : `<button class="btn-bubble-play touch-target" data-text="${this.escapeHtml(m.translation)}" data-original="${this.escapeHtml(m.original)}" data-lang="${m.isHmongTranslation ? "hmn" : "vi-VN"}" aria-label="${STRINGS.chat.playSpeech}">
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
                    <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon>
                    <path d="M15.54 8.46a5 5 0 0 1 0 7.07"></path>
                    <path d="M19.07 4.93a10 10 0 0 1 0 14.14"></path>
                  </svg>
                </button>`}
              </div>
            </div>

            <!-- Original sentence (small, muted) -->
            <div class="bubble-original">${this.escapeHtml(m.original)}</div>

            <!-- Translation (large, bold; Hmong in teal) -->
            ${m.isError ? `<div class="bubble-error-note" role="status">${this.escapeHtml(m.errorMessage || "Ch\u01B0a k\u1EBFt n\u1ED1i \u0111\u01B0\u1EE3c b\u1ED9 m\xE1y d\u1ECBch. H\xE3y ki\u1EC3m tra tr\u1EA1ng th\xE1i AI trong C\xE0i \u0111\u1EB7t.")}</div>` : `<div class="bubble-translation ${transColorClass}">${this.escapeHtml(m.translation)}</div>`}

            <!-- Bubble footer meta -->
            <div class="bubble-actions-row">
              <span class="bubble-footer-meta">${m.timestamp}</span>
            </div>
          </div>
        </article>
      `;
          }).join("");
          chatScroll.querySelectorAll(".btn-bubble-play").forEach((btn) => {
            btn.addEventListener("click", async () => {
              const text = btn.dataset.text;
              const original = btn.dataset.original;
              const lang = btn.dataset.lang;
              btn.classList.add("playing");
              await translatorService.speak(text, lang, original);
              btn.classList.remove("playing");
            });
          });
          chatScroll.querySelectorAll(".btn-bubble-pin").forEach((btn) => {
            btn.addEventListener("click", () => {
              const vi = btn.dataset.vi;
              const hmong = btn.dataset.hmong;
              const isVerified = hmong !== "[Hmoob \u2013 c\u1EA7n b\u1ED5 sung]";
              broadcastService.setSentence({ vi, hmong, verified: isVerified });
              if (window.__monglinkApp) {
                window.__monglinkApp.switchTab("broadcast");
              }
            });
          });
          requestAnimationFrame(() => {
            chatScroll.scrollTop = chatScroll.scrollHeight;
          });
        }
        escapeHtml(str) {
          if (!str) return "";
          return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
        }
      };
    }
  });

  // js/data/corpus.js
  function normalizeSearchText(str) {
    if (!str) return "";
    return str.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/đ/g, "d").trim();
  }
  var RPA_PHONETIC_GUIDE, CORPUS_DATA;
  var init_corpus = __esm({
    "js/data/corpus.js"() {
      RPA_PHONETIC_GUIDE = [
        {
          toneLetter: "-z",
          toneName: "Thanh S\u1EAFc Cao",
          pitchIcon: "\u2197\uFE0F",
          pitchContour: "Cao v\xFAt \xB7 \xC2m b\u1ED5ng",
          pitchNumber: "55",
          badgeBg: "linear-gradient(135deg, #c2410c 0%, #ea580c 100%)",
          badgeBorder: "#9a3412",
          accentColor: "#c2410c",
          description: "Ph\xE1t \xE2m \u1EDF \xE2m v\u1EF1c cao nh\u1EA5t, trong v\xE0 c\u0103ng. T\u01B0\u01A1ng t\u1EF1 d\u1EA5u s\u1EAFc b\u1ED5ng trong ti\u1EBFng Vi\u1EC7t.",
          sampleWord: "P\xEAz",
          samplePhonetic: "P\u1EBF (s\u1EAFc cao)",
          meaning: "Ch\xFAng t\xF4i / S\u1ED1 3",
          exampleSentence: "P\xEAz zos c\xF4ng an x\xE3 Nguy\u1EC5n Hu\u1EC7.",
          exampleMeaning: "Ch\xFAng t\xF4i l\xE0 C\xF4ng an x\xE3 Nguy\u1EC5n Hu\u1EC7.",
          audioId: "vits_msg_init_greeting"
        },
        {
          toneLetter: "-x",
          toneName: "Thanh Huy\u1EC1n Tr\u1EA7m",
          pitchIcon: "\u2198\uFE0F",
          pitchContour: "H\u1EA1 s\xE2u \xB7 \xC2m tr\u1EA7m",
          pitchNumber: "22",
          badgeBg: "linear-gradient(135deg, #0f766e 0%, #14b8a6 100%)",
          badgeBorder: "#115e59",
          accentColor: "#0f766e",
          description: "B\u1EAFt \u0111\u1EA7u \u1EDF \xE2m v\u1EF1c trung b\xECnh r\u1ED3i h\u1EA1 th\u1EA5p gi\u1ECDng xu\u1ED1ng s\xE2u v\xE0 \xEAm nh\u01B0 d\u1EA5u huy\u1EC1n.",
          sampleWord: "Nhox",
          samplePhonetic: "Nh\xF2 (huy\u1EC1n tr\u1EA7m)",
          meaning: "\u1EDE / Sinh s\u1ED1ng / Ch\xE0o",
          exampleSentence: "Nhox z\xF4ngx p\xEAx x\xEAnhv!",
          exampleMeaning: "Xin ch\xE0o b\xE0 con nh\xE2n d\xE2n!",
          audioId: "vits_dict_c_01"
        },
        {
          toneLetter: "-v",
          toneName: "Thanh H\u1ECFi L\u01B0\u1EE3n",
          pitchIcon: "\u2934\uFE0F",
          pitchContour: "L\u01B0\u1EE3n t\u1EEB gi\u1EEFa l\xEAn cao",
          pitchNumber: "35",
          badgeBg: "linear-gradient(135deg, #1d4ed8 0%, #3b82f6 100%)",
          badgeBorder: "#1e40af",
          accentColor: "#1d4ed8",
          description: "Gi\u1ECDng \u0111i\u1EC7u l\u01B0\u1EE3n t\u1EEB th\u1EA5p v\xFAt l\xEAn cao, mang s\u1EAFc th\xE1i h\u1ECFi han, bay b\u1ED5ng \u0111\u1EB7c tr\u01B0ng ti\u1EBFng M\xF4ng.",
          sampleWord: "Cuv / P\xEAx x\xEAnhv",
          samplePhonetic: "C\u0169 (h\u1ECFi v\xFAt)",
          meaning: "T\xF4i / B\xE0 con nh\xE2n d\xE2n",
          exampleSentence: "Cuv zos c\xE1n b\u1ED9 c\xF4ng an x\xE3.",
          exampleMeaning: "T\xF4i l\xE0 c\xE1n b\u1ED9 c\xF4ng an x\xE3.",
          audioId: "vits_qp_002"
        },
        {
          toneLetter: "-s",
          toneName: "Thanh N\u1EB7ng Ng\u1EAFn",
          pitchIcon: "\u26A1",
          pitchContour: "H\u1EA1 d\u1ED1c \xB7 Ng\u1EAFt d\u1EE9t kho\xE1t",
          pitchNumber: "31",
          badgeBg: "linear-gradient(135deg, #6d28d9 0%, #8b5cf6 100%)",
          badgeBorder: "#5b21b6",
          accentColor: "#6d28d9",
          description: "Gi\u1ECDng tr\u1EA7m th\u1EA5p, ng\u1EAFn v\xE0 bu\xF4ng d\u1EE9t kho\xE1t nh\u01B0 d\u1EA5u n\u1EB7ng ng\u1EAFt trong ti\u1EBFng Vi\u1EC7t.",
          sampleWord: "Cox / Zos",
          samplePhonetic: "C\u1ECD (n\u1EB7ng ng\u1EAFt)",
          meaning: "B\xE1c / B\u1EA1n / L\xE0",
          exampleSentence: "Cox muk qhov t\u01B0s tu\xF4x?",
          exampleMeaning: "B\xE1c \u0111i \u0111\xE2u v\u1EC1 \u0111\u1EA5y?",
          audioId: "vits_dict_c_27"
        },
        {
          toneLetter: "-r",
          toneName: "Thanh Th\u1EDF S\xE2u",
          pitchIcon: "\u{1F32C}\uFE0F",
          pitchContour: "Tr\u1EA7m th\u1EDF \xB7 Breathy Voice",
          pitchNumber: "213",
          badgeBg: "linear-gradient(135deg, #b45309 0%, #f59e0b 100%)",
          badgeBorder: "#92400e",
          accentColor: "#b45309",
          description: "\u0110\u1EB7c tr\u01B0ng ri\xEAng bi\u1EC7t c\u1EE7a ti\u1EBFng M\xF4ng: ph\xE1t \xE2m tr\u1EA7m k\xE8m lu\u1ED3ng h\u01A1i th\u1EDF th\u1EDF s\xE2u t\u1EEB cu\u1ED1ng h\u1ECDng.",
          sampleWord: "C\xEAr / Ts\xEAr",
          samplePhonetic: "C\xEA (th\u1EDF s\xE2u)",
          meaning: "\u0110\u01B0\u1EDDng \u0111i / Nh\xE0 \u1EDF",
          exampleSentence: "Muk c\xEAr roob nq\xEAx tsuv cev faz.",
          exampleMeaning: "\u0110i \u0111\u01B0\u1EDDng \u0111\xE8o d\u1ED1c ph\u1EA3i c\u1EA9n th\u1EADn.",
          audioId: "vits_dict_c_06"
        },
        {
          toneLetter: "-k",
          toneName: "Thanh Ng\u1EAFt Ngh\u1EBDn",
          pitchIcon: "\u{1F6D1}",
          pitchContour: "Tr\u1EA7m ng\u1EAFt \xB7 Kh\xE9p thanh qu\u1EA3n",
          pitchNumber: "21\u0294",
          badgeBg: "linear-gradient(135deg, #be123c 0%, #f43f5e 100%)",
          badgeBorder: "#9f1239",
          accentColor: "#be123c",
          description: "H\u1EA1 gi\u1ECDng r\u1EA5t th\u1EA5p v\xE0 \u0111\u1ED9t ng\u1ED9t kh\xE9p n\u1EAFp thanh m\xF4n t\u1EA1o \u0111\u1ED9 gi\u1EADt d\u1EE9t kho\xE1t.",
          sampleWord: "Ts\xE2uk / Tas",
          samplePhonetic: "Trau (ngh\u1EBDn gi\u1EADt)",
          meaning: "C\u1EA3m \u01A1n / Xong xu\xF4i",
          exampleSentence: "U\xF4 ts\xE2uk cox t\u01B0z \u0111ros c\xF4ng an u\xF4 c\xEA.",
          exampleMeaning: "C\u1EA3m \u01A1n b\xE1c \u0111\xE3 ph\u1ED1i h\u1EE3p c\xF9ng C\xF4ng an.",
          audioId: "vits_dict_c_02"
        },
        {
          toneLetter: "-l",
          toneName: "Thanh L\u1EEDng L\u01A1",
          pitchIcon: "\u3030\uFE0F",
          pitchContour: "Ng\xE2n d\xE0i l\u1EEDng l\u01A1",
          pitchNumber: "33~",
          badgeBg: "linear-gradient(135deg, #047857 0%, #10b981 100%)",
          badgeBorder: "#065f46",
          accentColor: "#047857",
          description: "Cao \u0111\u1ED9 gi\u1EEF \u1EDF m\u1EE9c trung b\xECnh v\xE0 h\u01A1i ng\xE2n d\xE0i ra, t\u1EA1o \xE2m s\u1EAFc th\xE2n thi\u1EC7n, tr\xECu m\u1EBFn.",
          sampleWord: "P\xEAx / N\xEAnhs",
          samplePhonetic: "P\xEA (ng\xE2n l\u1EEDng)",
          meaning: "B\xE0 con b\u1EA3n l\xE0ng",
          exampleSentence: "P\xEAx x\xEAnhv hauv j\xEAx jok.",
          exampleMeaning: "B\xE0 con trong b\u1EA3n l\xE0ng.",
          audioId: "vits_ex_001"
        },
        {
          toneLetter: "\u2205",
          toneName: "Thanh B\u1EB1ng T\u1EF1 Nhi\xEAn",
          pitchIcon: "\u27A1\uFE0F",
          pitchContour: "Ngang \u0111\u1EC1u ph\u1EB3ng",
          pitchNumber: "33",
          badgeBg: "linear-gradient(135deg, #334155 0%, #64748b 100%)",
          badgeBorder: "#1e293b",
          accentColor: "#334155",
          description: "T\u1EEB kh\xF4ng c\xF3 ph\u1EE5 \xE2m cu\u1ED1i ch\u1EC9 thanh \u0111i\u1EC7u. \u0110\u1ECDc ngang b\u1EB1ng, \u0111\u1EC1u gi\u1ECDng nh\u01B0 t\u1EEB kh\xF4ng d\u1EA5u ti\u1EBFng Vi\u1EC7t.",
          sampleWord: "U\xF4 / Cai",
          samplePhonetic: "U\xF4 (b\u1EB1ng ph\u1EB3ng)",
          meaning: "L\xE0m / Ph\xE1p lu\u1EADt / Quy t\u1EAFc",
          exampleSentence: "Txoj cai ph\xE1p lu\u1EADt.",
          exampleMeaning: "Quy \u0111\u1ECBnh c\u1EE7a ph\xE1p lu\u1EADt.",
          audioId: "vits_dict_c_23"
        }
      ];
      CORPUS_DATA = [
        {
          "id": "c_01",
          "category": "giay_to",
          "vi": "B\xE1c cho ch\xFAng t\xF4i ki\u1EC3m tra th\u1EBB C\u0103n c\u01B0\u1EDBc c\xF4ng d\xE2n.",
          "hmong": "Thov z\u01A1\u01B0s mu\xF4x th\u1EBB c\u0103n c\u01B0\u1EDBc r\xE2u p\xEAz saiz \u0111uz.",
          "phonetic": "th\xF2 d\u1EDB mu\xF4 th\u1EBB c\u0103n c\u01B0\u1EDBc rau p\u1EBF x\xE0i \u0111\xF9",
          "scenario": "Ki\u1EC3m tra th\u1EBB C\u0103n c\u01B0\u1EDBc c\xF4ng d\xE2n g\u1EAFn chip khi tu\u1EA7n tra ho\u1EB7c ti\u1EBFp d\xE2n.",
          "audioId": "vits_dict_c_01"
        },
        {
          "id": "c_02",
          "category": "giay_to",
          "vi": "B\xE1c c\xE0i \u1EE9ng d\u1EE5ng VNeID tr\xEAn \u0111i\u1EC7n tho\u1EA1i \u0111\u1EC3 l\xE0m th\u1EE7 t\u1EE5c gi\u1EA5y t\u1EDD.",
          "hmong": "Z\u01A1\u01B0s nruab \u1EE9ng d\u1EE5ng VNeID tr\xE2u xov t\xF4ng chi\xEA u\xF4 h\xE2ux l\u01B0v.",
          "phonetic": "d\u1EDB nrua \u1EE9ng d\u1EE5ng VNeID rau x\u1ED1 t\xF4ng tria u\xF4 h\u1EA9u l\u1EEB",
          "scenario": "H\u01B0\u1EDBng d\u1EABn b\xE0 con c\xE0i \u0111\u1EB7t \u0111\u1ECBnh danh \u0111i\u1EC7n t\u1EED VNeID.",
          "audioId": "vits_dict_c_02"
        },
        {
          "id": "c_03",
          "category": "giay_to",
          "vi": "L\xE0m th\u1EBB C\u0103n c\u01B0\u1EDBc c\xF4ng d\xE2n c\u1EA7n mang theo gi\u1EA5y khai sinh.",
          "hmong": "U\xF4 th\u1EBB c\u0103n c\u01B0\u1EDBc tsuv mu\xF4x nt\u01A1\u01B0r yug m\xEAnhu\xF4r.",
          "phonetic": "u\xF4 th\u1EBB c\u0103n c\u01B0\u1EDBc tr\u0169 mu\xF4 \u0111\u01A1\u01B0 d\u1EE5 m\xEAn-nhu\xF4",
          "scenario": "H\u01B0\u1EDBng d\u1EABn th\u1EE7 t\u1EE5c c\u1EA5p \u0111\u1ED5i CCCD cho c\xF4ng d\xE2n d\u01B0\u1EDBi 14 tu\u1ED5i v\xE0 ng\u01B0\u1EDDi l\u1EDBn.",
          "audioId": "vits_dict_c_03"
        },
        {
          "id": "c_04",
          "category": "giay_to",
          "vi": "B\xE1c \u0111\u1ECDc h\u1ECD t\xEAn v\xE0 ng\xE0y th\xE1ng n\u0103m sinh \u0111\u1EC3 \u0111\u1ED1i chi\u1EBFu h\u1ED3 s\u01A1.",
          "hmong": "Cox qhia npe thi\xEAz hnuz yug chi\xEA p\xEAz saiz.",
          "phonetic": "c\u1ECD khi\u1EA3 mpe thi\xEA n\xFA d\u1EE5 tria p\u1EBF x\xE0i",
          "scenario": "X\xE1c minh th\xF4ng tin c\xF4ng d\xE2n tr\xEAn h\u1EC7 th\u1ED1ng C\u01A1 s\u1EDF d\u1EEF li\u1EC7u qu\u1ED1c gia.",
          "audioId": "vits_dict_c_04"
        },
        {
          "id": "c_05",
          "category": "giay_to",
          "vi": "B\xE1c ki\u1EC3m tra l\u1EA1i th\xF4ng tin r\u1ED3i k\xFD t\xEAn v\xE0o bi\xEAn b\u1EA3n n\xE0y.",
          "hmong": "Z\u01A1\u01B0s saiz npe tag zix sau npe tr\xE2u bi\xEAn b\u1EA3n no.",
          "phonetic": "d\u1EDB x\xE0i mpe tag zix xao mpe rau bi\xEAn b\u1EA3n no",
          "scenario": "K\xFD nh\u1EADn bi\xEAn b\u1EA3n l\xE0m vi\u1EC7c ho\u1EB7c bi\xEAn b\u1EA3n h\xE0nh ch\xEDnh.",
          "audioId": "vits_dict_c_05"
        },
        {
          "id": "c_06",
          "category": "cu_tru",
          "vi": "C\xF3 ng\u01B0\u1EDDi \u1EDF n\u01A1i kh\xE1c m\u1EDBi \u0111\u1EBFn x\xF3m \u1EDF nh\u1EDD ph\u1EA3i khai b\xE1o t\u1EA1m tr\xFA.",
          "hmong": "Mu\xF4x n\xEAnhs l\u01A1\u01B0v tu\xF4x nhoz tsuv sau npe nhox tr\u01A1\u01B0r qang.",
          "phonetic": "mu\xF4 n\u1EC1nh l\u1EDD tu\xF4 nh\xF2 tr\u0169 xao mpe nh\xF2 tr\u01A1\u01B0 cang",
          "scenario": "Qu\u1EA3n l\xFD nh\xE2n kh\u1EA9u, \u0111\u0103ng k\xFD t\u1EA1m tr\xFA cho kh\xE1ch l\u1EA1 \u0111\u1EBFn x\xF3m.",
          "audioId": "vits_dict_c_06"
        },
        {
          "id": "c_07",
          "category": "cu_tru",
          "vi": "Th\u1EE7 t\u1EE5c \u0111\u0103ng k\xFD th\u01B0\u1EDDng tr\xFA l\xE0m t\u1EA1i C\xF4ng an x\xE3 Nguy\u1EC5n Hu\u1EC7.",
          "hmong": "Sau npe nhox ruaj khov u\xF4 tr\xE2u C\xF4ng an x\xE3 Nguy\u1EC5n Hu\u1EC7.",
          "phonetic": "xao mpe nh\xF2 rua kh\xF2 u\xF4 rau C\xF4ng an x\xE3 Nguy\u1EC5n Hu\u1EC7",
          "scenario": "H\u01B0\u1EDBng d\u1EABn gi\u1EA3i quy\u1EBFt th\u1EE7 t\u1EE5c \u0111\u0103ng k\xFD th\u01B0\u1EDDng tr\xFA cho b\xE0 con.",
          "audioId": "vits_dict_c_07"
        },
        {
          "id": "c_08",
          "category": "cu_tru",
          "vi": "B\xE0 con \u0111i l\xE0m \u0103n xa b\u1EA3n c\u1EA7n khai b\xE1o t\u1EA1m v\u1EAFng.",
          "hmong": "Muk l\u01A1\u01B0r qang u\xF4 h\xE2ux l\u01B0v tsuv qhia tr\xE2u c\xF4ng an x\xE3.",
          "phonetic": "m\xF9 l\u01A1\u01B0 cang u\xF4 h\u1EA9u l\u1EEB tr\u0169 khi\u1EA3 rau c\xF4ng an x\xE3",
          "scenario": "Qu\u1EA3n l\xFD c\xF4ng d\xE2n \u0111i lao \u0111\u1ED9ng ngo\xE0i t\u1EC9nh ho\u1EB7c \u0111i l\xE0m \u0103n xa.",
          "audioId": "vits_dict_c_08"
        },
        {
          "id": "c_09",
          "category": "cu_tru",
          "vi": "Gia \u0111\xECnh b\xE1c hi\u1EC7n t\u1EA1i c\xF3 bao nhi\xEAu ng\u01B0\u1EDDi \u0111ang \u1EDF nh\xE0?",
          "hmong": "Cox ts\xEAr mu\xF4x p\xEAx ts\u0103ngx l\xEAnhx n\xEAnhs \u0111az nhoz ts\xEAr?",
          "phonetic": "c\u1ECD tr\xEA mu\xF4 p\xEA tr\u0103ng l\u1EC1nh n\u1EC1nh \u0111a nh\xF2 tr\xEA",
          "scenario": "R\xE0 so\xE1t s\u1ED1 l\u01B0\u1EE3ng nh\xE2n kh\u1EA9u th\u1EF1c t\u1EBF c\u01B0 tr\xFA t\u1EA1i \u0111\u1ECBa b\xE0n.",
          "audioId": "vits_dict_c_09"
        },
        {
          "id": "c_10",
          "category": "cu_tru",
          "vi": "Ai l\xE0 ch\u1EE7 h\u1ED9 \u0111\u1EE9ng t\xEAn trong gia \u0111\xECnh c\u1EE7a b\xE1c?",
          "hmong": "Tus tswv ts\xEAr hauv cox ts\xEAr zos l\xEAnhx t\u01B0s?",
          "phonetic": "t\xFA tr\u1EEB tr\xEA h\u1EA3u c\u1ECD tr\xEA d\xF2 l\u1EC1nh t\u01B0",
          "scenario": "X\xE1c \u0111\u1ECBnh ch\u1EE7 h\u1ED9 ph\u1EE5c v\u1EE5 c\u1EADp nh\u1EADt d\u1EEF li\u1EC7u d\xE2n c\u01B0.",
          "audioId": "vits_dict_c_10"
        },
        {
          "id": "c_11",
          "category": "phap_luat",
          "vi": "Nh\xE0 n\u01B0\u1EDBc c\u1EA5m d\xF9ng s\xFAng k\xEDp, b\xE1c \u0111em n\u1ED9p cho C\xF4ng an x\xE3 nh\xE9.",
          "hmong": "Nh\xE0 n\u01B0\u1EDBc c\u1EA5m phom kws, z\u01A1\u01B0s chox tu\xF4x n\u1ED9p r\xE2u c\xF4ng an x\xE3 o.",
          "phonetic": "nh\xE0 n\u01B0\u1EDBc c\u1EA5m phom c\u1EEB, d\u1EDB tr\xF3 tu\xF4 n\u1ED9p rau c\xF4ng an x\xE3 o",
          "scenario": "Tuy\xEAn truy\u1EC1n v\u1EADn \u0111\u1ED9ng thu h\u1ED3i s\xFAng k\xEDp t\u1EF1 ch\u1EBF s\u0103n b\u1EAFn.",
          "audioId": "vits_dict_c_11"
        },
        {
          "id": "c_12",
          "category": "phap_luat",
          "vi": "T\u1EF1 gi\xE1c giao n\u1ED9p s\xFAng s\u0103n v\xE0 ph\xE1o n\u1ED5 s\u1EBD kh\xF4ng b\u1ECB x\u1EED ph\u1EA1t.",
          "hmong": "Txaus si\xEAz mu\xF4x phom thi\xEAz ph\xE1o n\u1ED9p ces tsik tr\xE2us ph\u1EA1t.",
          "phonetic": "tr\xE2u si\xEA mu\xF4 phom thi\xEA ph\xE1o n\u1ED9p ch\xE8 tr\xEC tr\u1EA7u ph\u1EA1t",
          "scenario": "Ch\xEDnh s\xE1ch khoan h\u1ED3ng c\u1EE7a Nh\xE0 n\u01B0\u1EDBc \u0111\u1ED1i v\u1EDBi ng\u01B0\u1EDDi t\u1EF1 gi\xE1c giao n\u1ED9p v\u0169 kh\xED.",
          "audioId": "vits_dict_c_12"
        },
        {
          "id": "c_13",
          "category": "phap_luat",
          "vi": "Gia \u0111\xECnh b\u1ECB k\u1EBB gian tr\u1ED9m c\u1EAFp tr\xE2u b\xF2 h\xE3y b\xE1o ngay cho C\xF4ng an.",
          "hmong": "Tr\xE2us n\xEAnhs nyiaz nyuj l\u01A1\u01B0v, qhia tr\xE2u c\xF4ng an x\xE3 tsik l\u01A1\u01B0v.",
          "phonetic": "tr\u1EA7u n\u1EC1nh nh\u0129 nyu l\u1EDD, khi\u1EA3 rau c\xF4ng an x\xE3 tr\xEC l\u1EDD",
          "scenario": "Ti\u1EBFp nh\u1EADn tin b\xE1o t\u1ED9i ph\u1EA1m tr\u1ED9m c\u1EAFp t\xE0i s\u1EA3n c\u1EE7a b\xE0 con.",
          "audioId": "vits_dict_c_13"
        },
        {
          "id": "c_14",
          "category": "phap_luat",
          "vi": "C\xF3 ng\u01B0\u1EDDi l\u1EA1 v\xE0o b\u1EA3n x\xFAi gi\u1EE5c \u0111i xa ph\u1EA3i b\xE1o cho C\xF4ng an.",
          "hmong": "Mu\xF4x n\xEAnhs l\u01A1\u01B0v tu\xF4x jok ntxias muk \u0111\xEAx, qhia tr\xE2u c\xF4ng an.",
          "phonetic": "mu\xF4 n\u1EC1nh l\u1EDD tu\xF4 d\u1ECD ch\xECa m\xF9 \u0111\u1EBF, khi\u1EA3 rau c\xF4ng an",
          "scenario": "C\u1EA3nh gi\xE1c ph\xF2ng ng\u1EEBa t\u1ED9i ph\u1EA1m mua b\xE1n ng\u01B0\u1EDDi v\xE0 l\u1EEBa \u0111\u1EA3o qua bi\xEAn gi\u1EDBi.",
          "audioId": "vits_dict_c_14"
        },
        {
          "id": "c_15",
          "category": "phap_luat",
          "vi": "B\xE0 con c\u1EA3nh gi\xE1c, kh\xF4ng nghe l\u1EDDi k\u1EBB x\u1EA5u l\u1EEBa \u0111\u1EA3o tr\xEAn m\u1EA1ng.",
          "hmong": "Cev faz n\xEAnhs dag ntxias s\xE2uv m\u1EA1ng xov t\xF4ng, tsik tr\xE2us mloog.",
          "phonetic": "c\u1ECD f\xE1 n\u1EC1nh \u0111\u1EA1 ch\xECa s\u1EA9u m\u1EA1ng x\u1ED1 t\xF4ng, tr\xEC tr\u1EA7u mloong",
          "scenario": "Tuy\xEAn truy\u1EC1n ph\xF2ng ch\u1ED1ng l\u1EEBa \u0111\u1EA3o chi\u1EBFm \u0111o\u1EA1t t\xE0i s\u1EA3n qua m\u1EA1ng vi\u1EC5n th\xF4ng.",
          "audioId": "vits_dict_c_15"
        },
        {
          "id": "c_16",
          "category": "ma_tuy",
          "vi": "Thu\u1ED1c phi\u1EC7n v\xE0 ma t\xFAy l\xE0m tan n\xE1t gia \u0111\xECnh, h\u1EA1i s\u1EE9c kh\u1ECFe.",
          "hmong": "Tshuaj y\xEAx u\xF4 h\u1EA1i ts\xEAr n\xEAnhs thi\xEAz luz cev, tsik tr\xE2us \u0111ros.",
          "phonetic": "tru\u1EA3 y\u1EC1ng u\xF4 h\u1EA1i tr\xEA n\u1EC1nh thi\xEA l\xF9 c\u1ECD, tr\xEC tr\u1EA7u \u0111ros",
          "scenario": "Tuy\xEAn truy\u1EC1n ph\xF2ng ch\u1ED1ng hi\u1EC3m h\u1ECDa ma t\xFAy v\xE0 thu\u1ED1c phi\u1EC7n.",
          "audioId": "vits_dict_c_16"
        },
        {
          "id": "c_17",
          "category": "ma_tuy",
          "vi": "Ng\u01B0\u1EDDi nghi\u1EC7n ma t\xFAy h\xE3y \u0111\u1EBFn C\xF4ng an x\xE3 \u0111\u1EC3 \u0111\u01B0\u1EE3c gi\xFAp \u0111\u1EE1 cai nghi\u1EC7n.",
          "hmong": "N\xEAnhs h\xE2u tshuaj y\xEAx tu\xF4x c\xF4ng an x\xE3 chi\xEA t\xE2u paz.",
          "phonetic": "n\u1EC1nh h\xE2u tru\u1EA3 y\u1EC1ng tu\xF4 c\xF4ng an x\xE3 tria t\xE2u p\xE1",
          "scenario": "V\u1EADn \u0111\u1ED9ng ng\u01B0\u1EDDi nghi\u1EC7n tham gia c\xE1c ch\u01B0\u01A1ng tr\xECnh cai nghi\u1EC7n c\u1ED9ng \u0111\u1ED3ng.",
          "audioId": "vits_dict_c_17"
        },
        {
          "id": "c_18",
          "category": "xuat_nhap_canh",
          "vi": "V\u01B0\u1EE3t bi\xEAn tr\xE1i ph\xE9p l\xE0 vi ph\u1EA1m ph\xE1p lu\u1EADt v\xE0 r\u1EA5t nguy hi\u1EC3m.",
          "hmong": "Hla ciam t\xEAz zais zos txhaum cai thi\xEAz tr\xE2us nguy hi\u1EC3m.",
          "phonetic": "hla triam t\u1EBF d\xE0i d\xF2 th\u1EA7m cai thi\xEA tr\u1EA7u nguy hi\u1EC3m",
          "scenario": "Tuy\xEAn truy\u1EC1n ph\xF2ng ch\u1ED1ng xu\u1EA5t nh\u1EADp c\u1EA3nh tr\xE1i ph\xE9p qua \u0111\u01B0\u1EDDng m\xF2n bi\xEAn gi\u1EDBi.",
          "audioId": "vits_dict_c_18"
        },
        {
          "id": "c_19",
          "category": "xuat_nhap_canh",
          "vi": "Qua l\u1EA1i bi\xEAn gi\u1EDBi ph\u1EA3i l\xE0m th\u1EE7 t\u1EE5c gi\u1EA5y t\u1EDD \u0111\xFAng quy \u0111\u1ECBnh.",
          "hmong": "Hla ciam t\xEAz r\u01A1\u01B0s cai tsuv u\xF4 l\u01A1\u01B0r quy \u0111\u1ECBnh ph\xE1p lu\u1EADt.",
          "phonetic": "hla triam t\u1EBF r\u1EDB cai tr\u0169 u\xF4 l\u01A1\u01B0 quy \u0111\u1ECBnh ph\xE1p lu\u1EADt",
          "scenario": "H\u01B0\u1EDBng d\u1EABn quy ch\u1EBF bi\xEAn gi\u1EDBi v\xE0 xu\u1EA5t nh\u1EADp c\u1EA3nh h\u1EE3p ph\xE1p.",
          "audioId": "vits_dict_c_19"
        },
        {
          "id": "c_20",
          "category": "phap_luat",
          "vi": "Ch\xE0o b\xE0 con, h\xF4m nay gia \u0111\xECnh m\xECnh c\xF3 kh\u1ECFe kh\xF4ng?",
          "hmong": "Nhox z\xF4ngx p\xEAx x\xEAnhv, hnuz no ts\xEAr n\xEAnhs nhox z\xF4ngx t\xE2u?",
          "phonetic": "nh\xF2 d\xF4\xF4ng p\xEA x\u1EC7nh, n\xFA no tr\xEA n\u1EC1nh nh\xF2 d\xF4\xF4ng t\xE2u",
          "scenario": "C\xE2u ch\xE0o h\u1ECFi x\xE3 giao th\xE2n t\xECnh khi c\xE1n b\u1ED9 \u0111\u1EBFn th\u0103m h\u1ECFi b\u1EA3n l\xE0ng.",
          "audioId": "vits_dict_c_20"
        },
        {
          "id": "c_21",
          "category": "phap_luat",
          "vi": "T\xF4i l\xE0 c\xE1n b\u1ED9 C\xF4ng an ph\u1EE5 tr\xE1ch x\xF3m n\xE0y, c\xF3 vi\u1EC7c b\xE1c c\u1EE9 b\xE1o t\xF4i.",
          "hmong": "Cur zos c\xF4ng an ph\u1EE5 tr\xE1ch jok no, mu\xF4x vi\u1EC7c \u0111az tsi z\u01A1\u01B0s qhia cur.",
          "phonetic": "c\u01B0 d\xF2 c\xF4ng an ph\u1EE5 tr\xE1ch d\u1ECD no, mu\xF4 vi\u1EC7c \u0111\xE0 ch\xEC d\u1EDB khi\u1EA3 c\u01B0",
          "scenario": "C\xE1n b\u1ED9 C\xF4ng an x\xE3 gi\u1EDBi thi\u1EC7u ph\u1EE5 tr\xE1ch \u0111\u1ECBa b\xE0n.",
          "audioId": "vits_dict_c_21"
        },
        {
          "id": "c_22",
          "category": "phap_luat",
          "vi": "C\u1EA3m \u01A1n b\xE0 con \u0111\xE3 ph\u1ED1i h\u1EE3p t\xEDch c\u1EF1c c\xF9ng C\xF4ng an x\xE3.",
          "hmong": "U\xF4 ts\xE2uk p\xEAx x\xEAnhv t\u01B0z \u0111ros c\xF4ng an x\xE3 u\xF4 c\xEA z\xF4ngx.",
          "phonetic": "u\xF4 trau p\xEA x\u1EC7nh t\u1EE9 \u0111ros c\xF4ng an x\xE3 u\xF4 c\xEA d\xF4\xF4ng",
          "scenario": "C\u1EA3m \u01A1n nh\xE2n d\xE2n sau bu\u1ED5i l\xE0m vi\u1EC7c ho\u1EB7c sau \u0111\u1EE3t phong tr\xE0o.",
          "audioId": "vits_dict_c_22"
        },
        {
          "id": "c_23",
          "category": "phap_luat",
          "vi": "M\xF9a m\u01B0a \u0111i \u0111\u01B0\u1EDDng \u0111\xE8o d\u1ED1c s\u1EA1t l\u1EDF b\xE0 con ph\u1EA3i c\u1EA9n th\u1EADn.",
          "hmong": "Muk c\xEAr roob nq\xEAx ar s\u1EA1t l\u1EDF p\xEAx x\xEAnhv tsuv cev faz.",
          "phonetic": "m\xF9 c\xEA r\xF4ng nq\xE8 \u1EA1 s\u1EA1t l\u1EDF p\xEA x\u1EC7nh tr\u0169 c\u1ECD f\xE1",
          "scenario": "Nh\u1EAFc nh\u1EDF an to\xE0n giao th\xF4ng m\xF9a m\u01B0a l\u0169 tr\xEAn \u0111\u1ECBa b\xE0n x\xE3 Nguy\u1EC5n Hu\u1EC7.",
          "audioId": "vits_dict_c_23"
        },
        {
          "id": "c_24",
          "category": "phap_luat",
          "vi": "Th\u1EE7 t\u1EE5c h\u1ED3 s\u01A1 \u0111\xE3 l\xE0m xong r\u1ED3i, b\xE1c c\xF3 th\u1EC3 v\u1EC1 nh\xE0.",
          "hmong": "H\xE2ux l\u01B0v h\u1ED3 s\u01A1 u\xF4 tas l\u01A1\u01B0v, z\u01A1\u01B0s muk ts\xEAr lo l\u01A1\u01B0v.",
          "phonetic": "h\u1EA9u l\u1EEB h\u1ED3 s\u01A1 u\xF4 tag l\u1EDD, d\u1EDB m\xF9 tr\xEA lo l\u1EDD",
          "scenario": "Th\xF4ng b\xE1o ho\xE0n t\u1EA5t th\u1EE7 t\u1EE5c h\xE0nh ch\xEDnh t\u1EA1i b\u1ED9 ph\u1EADn ti\u1EBFp d\xE2n.",
          "audioId": "vits_dict_c_24"
        },
        {
          "id": "c_25",
          "category": "phap_luat",
          "vi": "B\xE1c \u0111i\u1EC1n \u0111\u1EA7y \u0111\u1EE7 th\xF4ng tin c\xE1 nh\xE2n v\xE0o t\u1EDD m\u1EABu n\xE0y.",
          "hmong": "Cox sau th\xF4ng tin c\xE1 nh\xE2n tr\xE2u daim nt\u01A1\u01B0r no.",
          "phonetic": "c\u1ECD xao th\xF4ng tin c\xE1 nh\xE2n rau \u0111aim \u0111\u01A1\u01B0 no",
          "scenario": "H\u01B0\u1EDBng d\u1EABn k\xEA khai bi\u1EC3u m\u1EABu h\u1ED3 s\u01A1 c\xF4ng an.",
          "audioId": "vits_dict_c_25"
        },
        {
          "id": "c_26",
          "category": "phap_luat",
          "vi": "Tr\u1EE5 s\u1EDF C\xF4ng an x\xE3 Nguy\u1EC5n Hu\u1EC7 \u1EDF v\u1ECB tr\xED n\xE0o?",
          "hmong": "Tr\u1EE5 s\u1EDF C\xF4ng an x\xE3 Nguy\u1EC5n Hu\u1EC7 nhoz qhov t\u01B0s?",
          "phonetic": "tr\u1EE5 s\u1EDF C\xF4ng an x\xE3 Nguy\u1EC5n Hu\u1EC7 nh\xF2 kh\u1ED1 t\u01B0",
          "scenario": "H\u1ECFi \u0111\u01B0\u1EDDng v\xE0 ch\u1EC9 d\u1EABn \u0111\u1EBFn tr\u1EE5 s\u1EDF l\xE0m vi\u1EC7c c\u1EE7a C\xF4ng an x\xE3.",
          "audioId": "vits_dict_c_26"
        },
        {
          "id": "c_27",
          "category": "phap_luat",
          "vi": "Cho t\xF4i h\u1ECFi ch\u1ED7 \u0111i v\u1EC7 sinh \u1EDF ph\xEDa n\xE0o?",
          "hmong": "Ch\u01A1\u01B0x tso zis nhoz qhov t\u01B0s?",
          "phonetic": "tr\u1EDD tso d\xEC nh\xF2 kh\u1ED1 t\u01B0",
          "scenario": "Ch\u1EC9 d\u1EABn khu v\u1EC7 sinh c\xF4ng c\u1ED9ng t\u1EA1i nh\xE0 v\u0103n h\xF3a ho\u1EB7c tr\u1EE5 s\u1EDF x\xE3.",
          "audioId": "vits_dict_c_27"
        }
      ];
    }
  });

  // js/components/DictionaryTab.js
  var DictionaryTab;
  var init_DictionaryTab = __esm({
    "js/components/DictionaryTab.js"() {
      init_strings();
      init_state();
      init_corpus();
      init_translatorService();
      init_broadcastService();
      DictionaryTab = class {
        constructor(containerElement) {
          this.container = containerElement;
          this.activeView = "vocab";
          this.expandedCards = /* @__PURE__ */ new Set();
          this.voiceSampleIndex = 0;
          this.renderShell();
          this.bindEvents();
          this.renderContent();
          store.subscribe((state) => {
            this.updateCategoryPills(state.dictionaryFilter);
          });
        }
        renderShell() {
          this.container.innerHTML = `
      <!-- Educational & Reference Header Segmented Control -->
      <section class="dict-segmented-header" aria-label="B\u1ED9 ch\u1ECDn ch\u1EBF \u0111\u1ED9 c\u1EA9m nang">
        <div class="segmented-pill-container" role="tablist">
          <button class="segmented-pill active" id="btn-mode-vocab" type="button" role="tab" aria-selected="true">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
              <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"></path>
              <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"></path>
            </svg>
            <span>Thu\u1EADt ng\u1EEF (27)</span>
          </button>
          <button class="segmented-pill" id="btn-mode-tones" type="button" role="tab" aria-selected="false">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
              <path d="M9 18V5l12-2v13"></path>
              <circle cx="6" cy="18" r="3"></circle>
              <circle cx="18" cy="16" r="3"></circle>
            </svg>
            <span>8 Thanh \u0111i\u1EC7u RPA</span>
          </button>
        </div>
      </section>

      <!-- Vocabulary View Container -->
      <section id="dict-vocab-view" class="dict-view-section">
        <div class="dict-search-header">
          <div class="search-input-box">
            <svg class="search-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <circle cx="11" cy="11" r="8"></circle>
              <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
            </svg>
            <input type="search" class="dict-input-field" id="dict-search-input"
              placeholder="${STRINGS.dictionary.searchPlaceholder}"
              aria-label="${STRINGS.dictionary.searchPlaceholder}"
              autocomplete="off">
          </div>

          <div class="dict-categories-scroll" role="tablist">
            ${Object.entries(STRINGS.dictionary.categories).map(([key, name]) => `
              <button class="category-chip ${key === "all" ? "active" : ""}" data-cat="${key}" type="button" role="tab" aria-selected="${key === "all"}">
                ${name}
              </button>
            `).join("")}
          </div>
        </div>

        <main class="dict-list-area" id="dict-cards-list" role="region" aria-label="Danh m\u1EE5c thu\u1EADt ng\u1EEF"></main>
      </section>

      <!-- Polished Tone Rules View Container (Hidden by default) -->
      <section id="dict-tones-view" class="dict-view-section" style="display: none;">
        <div class="tones-back-row">
          <button id="btn-tones-return" class="tones-return-pill" type="button" aria-label="Quay l\u1EA1i danh s\xE1ch t\u1EEB \u0111i\u1EC3n">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
              <line x1="19" y1="12" x2="5" y2="12"></line>
              <polyline points="12 19 5 12 12 5"></polyline>
            </svg>
            <span>Quay l\u1EA1i 27 Thu\u1EADt ng\u1EEF nghi\u1EC7p v\u1EE5</span>
          </button>
        </div>

        <div class="tones-intro-banner">
          <div class="tones-banner-header">
            <span class="tones-bulb-icon">\u{1F4A1}</span>
            <span class="tones-banner-title">Quy t\u1EAFc 8 Thanh \u0111i\u1EC7u ch\u1EEF M\xF4ng RPA</span>
          </div>
          <p class="tones-banner-text">
            Ch\u1EEF Hmong RPA kh\xF4ng d\xF9ng d\u1EA5u tr\xEAn nguy\xEAn \xE2m (nh\u01B0 \xE1, \xE0, \u1EA3). Thay v\xE0o \u0111\xF3, <b>ch\u1EEF c\xE1i ph\u1EE5 \xE2m cu\u1ED1i c\xF9ng ch\xEDnh l\xE0 k\xFD hi\u1EC7u thanh \u0111i\u1EC7u</b> (tr\u1EEB t\u1EEB kh\xF4ng c\xF3 ch\u1EEF c\xE1i cu\u1ED1i l\xE0 thanh b\u1EB1ng \u2205).
          </p>
        </div>
        <div class="tones-cards-scroll-container" id="tones-cards-list"></div>
      </section>
    `;
        }
        bindEvents() {
          const btnVocab = this.container.querySelector("#btn-mode-vocab");
          const btnTones = this.container.querySelector("#btn-mode-tones");
          const vocabView = this.container.querySelector("#dict-vocab-view");
          const tonesView = this.container.querySelector("#dict-tones-view");
          const switchMode = (mode) => {
            this.activeView = mode;
            if (mode === "vocab") {
              btnVocab.classList.add("active");
              btnVocab.setAttribute("aria-selected", "true");
              btnTones.classList.remove("active");
              btnTones.setAttribute("aria-selected", "false");
              vocabView.style.display = "flex";
              tonesView.style.display = "none";
              this.renderList();
            } else {
              btnTones.classList.add("active");
              btnTones.setAttribute("aria-selected", "true");
              btnVocab.classList.remove("active");
              btnVocab.setAttribute("aria-selected", "false");
              vocabView.style.display = "none";
              tonesView.style.display = "flex";
              this.renderToneGuide();
            }
          };
          btnVocab.addEventListener("click", () => switchMode("vocab"));
          btnTones.addEventListener("click", () => switchMode("tones"));
          const btnReturn = this.container.querySelector("#btn-tones-return");
          if (btnReturn) {
            btnReturn.addEventListener("click", () => switchMode("vocab"));
          }
          const input = this.container.querySelector("#dict-search-input");
          const catChips = this.container.querySelectorAll(".category-chip");
          input.addEventListener("input", (e) => {
            store.setState({ query: e.target.value.trim() });
            this.renderList();
          });
          catChips.forEach((chip) => {
            chip.addEventListener("click", () => {
              const cat = chip.dataset.cat;
              store.setState({ dictionaryFilter: cat });
              this.renderList();
            });
          });
        }
        renderContent() {
          this.renderList();
        }
        updateCategoryPills(activeCat) {
          this.container.querySelectorAll(".category-chip").forEach((chip) => {
            const isActive = chip.dataset.cat === activeCat;
            chip.classList.toggle("active", isActive);
            chip.setAttribute("aria-selected", isActive);
          });
        }
        getFilteredData() {
          const state = store.getState();
          const query = normalizeSearchText(state.query);
          const filter = state.dictionaryFilter;
          return CORPUS_DATA.filter((item) => {
            const matchCat = filter === "all" || item.category === filter;
            if (!matchCat) return false;
            if (!query) return true;
            const matchVi = normalizeSearchText(item.vi).includes(query);
            const matchHmong = normalizeSearchText(item.hmong).includes(query);
            const matchPhonetic = item.phonetic ? normalizeSearchText(item.phonetic).includes(query) : false;
            return matchVi || matchHmong || matchPhonetic;
          });
        }
        renderList() {
          const listEl = this.container.querySelector("#dict-cards-list");
          const filtered = this.getFilteredData();
          if (filtered.length === 0) {
            listEl.innerHTML = `
        <div class="dict-empty-state">
          <div class="dict-empty-title">${STRINGS.dictionary.emptyTitle}</div>
          <div class="dict-empty-note">${STRINGS.dictionary.emptyNote}</div>
        </div>
      `;
            return;
          }
          listEl.innerHTML = filtered.map((item) => {
            const categoryName = STRINGS.dictionary.categories[item.category] || item.category || "Kh\xE1c";
            return `
        <article class="dict-card" data-id="${item.id}" tabindex="0" role="region">
          <div class="dict-card-main">
            <div class="dict-card-terms">
              <!-- D\xF2ng 1: C\xE2u ti\u1EBFng Vi\u1EC7t ho\xE0n ch\u1EC9nh -->
              <div class="dict-term-vi" style="font-size: 14.5px; font-weight: 800; color: #1E293B; line-height: 1.45;">
                ${this.escapeHtml(item.vi)}
              </div>

              <!-- D\xF2ng 2: C\xE2u ch\u1EEF M\xF4ng RPA chu\u1EA9n -->
              <div class="dict-term-hmong" style="font-size: 13.5px; font-weight: 700; color: #0F766E; margin-top: 4px; line-height: 1.45;">
                ${this.escapeHtml(item.hmong)}
              </div>

              <!-- D\xF2ng 3: Phi\xEAn \xE2m \u0111\u1ECDc b\u1ED3i chu\u1EA9n cho c\u1EA3 c\xE2u -->
              ${item.phonetic ? `
                <div class="dict-phonetic-badge" style="margin-top: 6px; padding: 4px 10px; background: #F1F5F9; border-radius: 8px; font-size: 12px; color: #475569; display: inline-flex; align-items: center; gap: 6px;">
                  <span class="phonetic-icon">\u{1F4D6}</span>
                  <span>\u0110\u1ECDc b\u1ED3i: <b style="color: #9A3412;">${this.escapeHtml(item.phonetic)}</b></span>
                </div>
              ` : ""}

              <!-- Tag danh m\u1EE5c & Ng\u1EEF c\u1EA3nh -->
              <div class="dict-meta-row" style="margin-top: 8px; display: flex; align-items: center; gap: 8px; flex-wrap: wrap;">
                <span class="dict-tag-category" style="background: #FEF3C7; color: #92400E; font-size: 10.5px; font-weight: 800; padding: 2px 8px; border-radius: 6px;">
                  ${categoryName}
                </span>
                ${item.scenario ? `
                  <span class="dict-scenario-tag" style="font-size: 11px; color: #64748B;">
                    ${this.escapeHtml(item.scenario)}
                  </span>
                ` : ""}
              </div>
            </div>

            <!-- N\xFAt Nghe ph\xE1t \xE2m & Ghim sang ph\xE1t loa -->
            <div class="dict-card-actions">
              <button class="btn-card-audio touch-target" data-text="${this.escapeHtml(item.hmong)}" data-vi="${this.escapeHtml(item.vi)}" data-lang="hmn" title="Nghe ph\xE1t \xE2m ti\u1EBFng M\xF4ng" aria-label="Nghe ph\xE1t \xE2m ti\u1EBFng M\xF4ng">
                <svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor">
                  <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon>
                  <path d="M15.54 8.46a5 5 0 0 1 0 7.07"></path>
                </svg>
              </button>
              <button class="btn-card-pin touch-target" data-vi="${this.escapeHtml(item.vi)}" data-hmong="${this.escapeHtml(item.hmong)}" title="${STRINGS.dictionary.pinToBroadcast}" aria-label="${STRINGS.dictionary.pinToBroadcast}">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                  <path d="M16 3H8v2l2 2v5l-3 3v2h10v-2l-3-3V7l2-2V3z"></path>
                  <path d="M12 17v5"></path>
                </svg>
              </button>
            </div>
          </div>
        </article>
      `;
          }).join("");
          listEl.querySelectorAll(".btn-toggle-examples").forEach((btn) => {
            btn.addEventListener("click", (e) => {
              e.stopPropagation();
              const id = btn.dataset.id;
              if (this.expandedCards.has(id)) {
                this.expandedCards.delete(id);
              } else {
                this.expandedCards.add(id);
              }
              this.renderList();
            });
          });
          listEl.querySelectorAll(".btn-card-audio").forEach((btn) => {
            btn.addEventListener("click", (e) => {
              e.stopPropagation();
              const text = btn.dataset.text;
              const vi = btn.dataset.vi || "";
              const lang = btn.dataset.lang || "hmn";
              btn.classList.add("playing");
              translatorService.speak(text, lang, vi).finally(() => {
                btn.classList.remove("playing");
              });
            });
          });
          listEl.querySelectorAll(".btn-card-pin").forEach((btn) => {
            btn.addEventListener("click", (e) => {
              e.stopPropagation();
              const vi = btn.dataset.vi;
              const hmong = btn.dataset.hmong;
              broadcastService.setSentence({ vi, hmong, isVerified: true, source: "dict" });
              btn.style.color = "var(--color-primary)";
              setTimeout(() => {
                btn.style.color = "";
              }, 1200);
            });
          });
        }
        renderToneGuide() {
          const container = this.container.querySelector("#tones-cards-list");
          if (!container) return;
          container.innerHTML = RPA_PHONETIC_GUIDE.map((tone) => `
      <article class="tone-executive-card" data-tone="${this.escapeHtml(tone.toneLetter)}">
        
        <!-- Header row: Tone Badge, Title, Contour and Audio Button -->
        <div class="tone-card-header">
          <div class="tone-badge-and-title">
            <div class="tone-letter-capsule" style="width: 42px; height: 42px; min-width: 42px; max-width: 42px; border-radius: 12px; display: flex; align-items: center; justify-content: center; background: ${tone.accentColor || "#1E293B"}; color: #ffffff; font-size: 18px; font-weight: 900; flex-shrink: 0; box-shadow: 0 2px 6px rgba(0,0,0,0.12);">
              ${this.escapeHtml(tone.toneLetter)}
            </div>
            <div class="tone-titles-col">
              <div class="tone-name-heading">
                ${this.escapeHtml(tone.toneName)}
              </div>
              <div class="tone-pitch-row">
                <span class="tone-contour-icon">${tone.pitchIcon || "\u{1F3B5}"}</span>
                <span class="tone-contour-name">${this.escapeHtml(tone.pitchContour || "")}</span>
                <span class="tone-pitch-number-tag">Pitch ${this.escapeHtml(tone.pitchNumber || "")}</span>
              </div>
            </div>
          </div>


        </div>

        <!-- Description callout -->
        <div class="tone-description-box" style="border-left-color: ${tone.accentColor || "#B65E48"};">
          ${this.escapeHtml(tone.description)}
        </div>

        <!-- Structured Example Box -->
        <div class="tone-examples-table">
          <div class="tone-ex-line">
            <span class="tone-ex-field-tag">T\u1EEA M\u1EAAU:</span>
            <div class="tone-ex-content">
              <strong class="tone-rpa-word">${this.escapeHtml(tone.sampleWord)}</strong>
              <span class="tone-phonetic-badge">\u{1F5E3}\uFE0F ${this.escapeHtml(tone.samplePhonetic)}</span>
              <span class="tone-meaning-text">(${this.escapeHtml(tone.meaning)})</span>
            </div>
          </div>
          <div class="tone-ex-line">
            <span class="tone-ex-field-tag">C\xC2U M\u1EAAU:</span>
            <div class="tone-ex-content">
              <span class="tone-sentence-hmong">${this.escapeHtml(tone.exampleSentence)}</span>
              <span class="tone-sentence-vi">\u2794 ${this.escapeHtml(tone.exampleMeaning)}</span>
            </div>
          </div>
        </div>

      </article>
    `).join("");
        }
        escapeHtml(str) {
          if (!str) return "";
          return String(str).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#039;");
        }
      };
    }
  });

  // js/data/broadcastPhrases.js
  var BROADCAST_PRESETS;
  var init_broadcastPhrases = __esm({
    "js/data/broadcastPhrases.js"() {
      BROADCAST_PRESETS = [
        {
          id: "bc_01",
          category: "an_toan",
          vi: "B\xE0 con \u0111i l\u1EA1i tr\xEAn \u0111\u01B0\u1EDDng \u0111\xE8o d\u1ED1c s\u1EA1t l\u1EDF ph\u1EA3i c\u1EA9n th\u1EADn.",
          hmong: "P\xEAx x\xEAnhv muk c\xEAr roob nq\xEAx ar s\u1EA1t l\u1EDF tsuv cev faz.",
          verified: true
        },
        {
          id: "bc_02",
          category: "chao_hoi",
          vi: "Xin ch\xE0o b\xE0 con nh\xE2n d\xE2n trong x\xF3m b\u1EA3n.",
          hmong: "Nhox z\xF4ngx cov p\xEAx x\xEAnhv hauv j\xEAx jok.",
          verified: true
        },
        {
          id: "bc_03",
          category: "cam_on",
          vi: "C\u1EA3m \u01A1n b\xE0 con \u0111\xE3 t\xEDch c\u1EF1c h\u1ED7 tr\u1EE3 C\xF4ng an x\xE3 gi\u1EEF g\xECn an ninh tr\u1EADt t\u1EF1.",
          hmong: "U\xF4 ts\xE2uk cov p\xEAx x\xEAnhv t\u01B0z \u0111ros c\xF4ng an x\xE3 u\xF4 c\xEA.",
          verified: true
        },
        {
          id: "bc_04",
          category: "phong_chong_ma_tuy",
          vi: "To\xE0n d\xE2n t\xEDch c\u1EF1c tham gia ph\xF2ng ch\u1ED1ng ma t\xFAy, b\u1EA3o v\u1EC7 b\u1EA3n l\xE0ng.",
          hmong: "Tangs j\xEAx jok c\xEA u\xF4 c\xEA tiv thaiv tshuaj y\xEAx hauv jok.",
          verified: true
        },
        {
          id: "bc_05",
          category: "giao_nop_vu_khi",
          vi: "V\u1EADn \u0111\u1ED9ng b\xE0 con t\u1EF1 gi\xE1c giao n\u1ED9p s\xFAng k\xEDp, v\u0169 kh\xED t\u1EF1 ch\u1EBF \u0111\u1EC3 b\u1EA3o \u0111\u1EA3m an to\xE0n.",
          hmong: "C\u1EA5m tu\xF4 thi\xEAz khaws phom kws, mu\xF4x tu\xF4x r\xE2u c\xF4ng an x\xE3.",
          verified: true
        },
        {
          id: "bc_06",
          category: "cu_tru_vneid",
          vi: "B\xE0 con c\xE0i \u1EE9ng d\u1EE5ng VNeID v\xE0 mang c\u0103n c\u01B0\u1EDBc \u0111\u1EBFn nh\xE0 v\u0103n h\xF3a \u0111\u1EC3 l\xE0m th\u1EE7 t\u1EE5c.",
          hmong: "Cox nruab VNeID tr\xE2u xov t\xF4ng thi\xEAz chox th\u1EBB c\u0103n c\u01B0\u1EDBc tu\xF4x u\xF4 h\xE2ux l\u01B0v.",
          verified: true
        },
        {
          id: "bc_07",
          category: "canh_giac_toi_pham",
          vi: "B\xE0 con n\xE2ng cao c\u1EA3nh gi\xE1c ph\xF2ng ch\u1ED1ng tr\u1ED9m c\u1EAFp v\xE0 kh\xF4ng v\u01B0\u1EE3t bi\xEAn tr\xE1i ph\xE9p.",
          hmong: "Cev faz n\xEAnhs nyiaz khangz thi\xEAz tsik tr\xE2us hla ciam t\xEAz zais.",
          verified: true
        }
      ];
    }
  });

  // js/components/BottomSheet.js
  function normalizeSearch(value) {
    return String(value || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLocaleLowerCase("vi-VN").trim();
  }
  var CATEGORY_LABELS, BottomSheet;
  var init_BottomSheet = __esm({
    "js/components/BottomSheet.js"() {
      init_strings();
      init_state();
      init_broadcastService();
      init_broadcastPhrases();
      init_corpus();
      CATEGORY_LABELS = {
        an_toan: "An to\xE0n",
        chao_hoi: "Ch\xE0o h\u1ECFi",
        cam_on: "C\u1EA3m \u01A1n",
        phong_chong_ma_tuy: "Ph\xF2ng ch\u1ED1ng ma t\xFAy",
        giao_nop_vu_khi: "V\u1EADn \u0111\u1ED9ng giao n\u1ED9p v\u0169 kh\xED",
        cu_tru_vneid: "C\u01B0 tr\xFA & VNeID",
        canh_giac_toi_pham: "Ph\xF2ng ch\u1ED1ng t\u1ED9i ph\u1EA1m",
        hoi_thoai: "H\u1ED9i tho\u1EA1i",
        tu_dien: "T\u1EEB \u0111i\u1EC3n",
        phap_luat: "Ph\xE1p lu\u1EADt"
      };
      BottomSheet = class {
        constructor(overlayElement) {
          this.overlay = overlayElement;
          this.trigger = overlayElement.parentElement?.parentElement?.querySelector("#btn-change-sentence");
          this.activeSource = "preset";
          this.activeCategory = "all";
          this.searchQuery = "";
          this.items = [];
          this.filteredItems = [];
          this.render();
          this.bindEvents();
        }
        render() {
          this.overlay.className = "bottom-sheet-overlay";
          this.overlay.innerHTML = `
      <section class="bottom-sheet-dialog" role="dialog" aria-modal="true" aria-labelledby="sheet-title">
        <div class="bottom-sheet-handle" aria-hidden="true"></div>
        <header class="bottom-sheet-head">
          <div class="sheet-title-group">
            <h2 class="bottom-sheet-title" id="sheet-title">Ch\u1ECDn c\xE2u ph\xE1t loa</h2>
            <span class="sheet-result-count" id="sheet-result-count" aria-live="polite"></span>
          </div>
          <button class="btn-sheet-close touch-target" id="btn-close-sheet" type="button" aria-label="\u0110\xF3ng danh s\xE1ch c\xE2u">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true">
              <path d="m18 6-12 12M6 6l12 12"></path>
            </svg>
          </button>
        </header>

        <div class="sheet-tabs-row" role="tablist" aria-label="Ngu\u1ED3n c\xE2u">
          <button class="sheet-tab-btn active" data-source="preset" type="button" role="tab" aria-label="C\xE2u m\u1EABu" aria-selected="true">C\xE2u m\u1EABu</button>
          <button class="sheet-tab-btn" data-source="chat" type="button" role="tab" aria-label="H\u1ED9i tho\u1EA1i" aria-selected="false">H\u1ED9i tho\u1EA1i</button>
          <button class="sheet-tab-btn" data-source="dict" type="button" role="tab" aria-label="T\u1EEB \u0111i\u1EC3n" aria-selected="false">T\u1EEB \u0111i\u1EC3n</button>
        </div>

        <div class="sheet-search-wrap">
          <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
            <circle cx="11" cy="11" r="7"></circle><path d="m20 20-4-4"></path>
          </svg>
          <input id="sheet-search" class="sheet-search-input" type="search" autocomplete="off" placeholder="T\xECm c\xE2u ti\u1EBFng Vi\u1EC7t ho\u1EB7c ti\u1EBFng M\xF4ng...">
          <button type="button" id="btn-clear-sheet-search" class="btn-clear-search" style="display: none;" aria-label="X\xF3a t\xECm ki\u1EBFm">\u2715</button>
        </div>

        <div class="sheet-category-row" id="sheet-category-filter" aria-label="L\u1ECDc theo ch\u1EE7 \u0111\u1EC1"></div>
        <div class="sheet-items-scroll" id="sheet-items-list" role="listbox" aria-label="C\xE2u c\xF3 th\u1EC3 ch\u1ECDn"></div>
      </section>
    `;
        }
        bindEvents() {
          this.overlay.querySelector("#btn-close-sheet").addEventListener("click", () => this.close());
          this.overlay.addEventListener("click", (event) => {
            if (event.target === this.overlay) this.close();
            const option = event.target.closest("[data-idx]");
            if (!option || !this.overlay.contains(option)) return;
            const selected = this.filteredItems[Number(option.dataset.idx)];
            if (selected) {
              broadcastService.setSentence(selected);
              this.close();
            }
          });
          const searchInput = this.overlay.querySelector("#sheet-search");
          const clearBtn = this.overlay.querySelector("#btn-clear-sheet-search");
          searchInput.addEventListener("input", (event) => {
            this.searchQuery = event.target.value;
            if (clearBtn) {
              clearBtn.style.display = this.searchQuery ? "flex" : "none";
            }
            this.renderItems();
          });
          if (clearBtn) {
            clearBtn.addEventListener("click", () => {
              this.searchQuery = "";
              searchInput.value = "";
              clearBtn.style.display = "none";
              searchInput.focus();
              this.renderItems();
            });
          }
          this.overlay.querySelector("#sheet-category-filter").addEventListener("click", (event) => {
            const button = event.target.closest("[data-category]");
            if (!button) return;
            this.activeCategory = button.dataset.category;
            this.renderItems();
          });
          this.overlay.querySelectorAll(".sheet-tab-btn").forEach((button) => {
            button.addEventListener("click", () => {
              this.activeSource = button.dataset.source;
              this.activeCategory = "all";
              this.overlay.querySelectorAll(".sheet-tab-btn").forEach((tab) => {
                const active = tab === button;
                tab.classList.toggle("active", active);
                tab.setAttribute("aria-selected", String(active));
              });
              this.populateItems();
            });
          });
          window.addEventListener("keydown", (event) => {
            if (event.key === "Escape" && this.overlay.classList.contains("open")) this.close();
          });
        }
        open() {
          this.activeSource = "preset";
          this.activeCategory = "all";
          this.searchQuery = "";
          const searchInput = this.overlay.querySelector("#sheet-search");
          if (searchInput) searchInput.value = "";
          const clearBtn = this.overlay.querySelector("#btn-clear-sheet-search");
          if (clearBtn) clearBtn.style.display = "none";
          this.overlay.querySelectorAll(".sheet-tab-btn").forEach((tab) => {
            const active = tab.dataset.source === "preset";
            tab.classList.toggle("active", active);
            tab.setAttribute("aria-selected", String(active));
          });
          this.overlay.classList.add("open");
          this.populateItems();
        }
        close() {
          this.overlay.classList.remove("open");
          this.trigger?.focus({ preventScroll: true });
        }
        populateItems() {
          if (this.activeSource === "preset") {
            this.items = BROADCAST_PRESETS.map((item) => ({ ...item }));
          } else if (this.activeSource === "chat") {
            this.items = store.getState().messages.filter((message) => !message.isError).map((message) => ({
              id: message.id,
              category: "hoi_thoai",
              vi: message.original,
              hmong: message.translation,
              verified: !message.isError && message.translation !== "[Hmoob \u2013 c\u1EA7n b\u1ED5 sung]",
              badge: message.source === "corpus" ? "T\u1EEB c\u1EA9m nang" : "H\u1ED9i tho\u1EA1i"
            }));
          } else {
            this.items = CORPUS_DATA.map((item) => ({
              id: item.id,
              category: item.category || "tu_dien",
              vi: item.vi,
              hmong: item.hmong,
              verified: !item.needsReview,
              badge: item.needsReview ? "Ch\u1EDD ki\u1EC3m duy\u1EC7t" : "\u0110\xE3 ki\u1EC3m duy\u1EC7t"
            }));
          }
          this.renderItems();
        }
        renderItems() {
          const categoryEl = this.overlay.querySelector("#sheet-category-filter");
          const countEl = this.overlay.querySelector("#sheet-result-count");
          const listEl = this.overlay.querySelector("#sheet-items-list");
          const categories = [...new Set(this.items.map((item) => item.category).filter(Boolean))];
          categoryEl.innerHTML = categories.length > 1 ? `<button class="sheet-category-chip ${this.activeCategory === "all" ? "active" : ""}" data-category="all" type="button">T\u1EA5t c\u1EA3</button>${categories.map((category) => `<button class="sheet-category-chip ${this.activeCategory === category ? "active" : ""}" data-category="${this.escapeHtml(category)}" type="button">${this.escapeHtml(CATEGORY_LABELS[category] || category.replace(/_/g, " "))}</button>`).join("")}` : "";
          const query = normalizeSearch(this.searchQuery);
          this.filteredItems = this.items.filter((item) => {
            const haystack = normalizeSearch(`${item.vi || ""} ${item.hmong || ""}`);
            return (!query || haystack.includes(query)) && (this.activeCategory === "all" || item.category === this.activeCategory);
          });
          const total = this.filteredItems.length;
          countEl.textContent = total > 100 ? `${total} c\xE2u (hi\u1EC3n th\u1ECB 100)` : `${total} c\xE2u`;
          if (!total) {
            listEl.innerHTML = '<div class="sheet-empty-state"><strong>Kh\xF4ng t\xECm th\u1EA5y c\xE2u ph\xF9 h\u1EE3p</strong><span>Th\u1EED ch\u1ECDn m\u1EE5c "T\u1EA5t c\u1EA3" ho\u1EB7c nh\u1EADp t\u1EEB kh\xF3a kh\xE1c.</span></div>';
            return;
          }
          listEl.innerHTML = this.filteredItems.slice(0, 100).map((item, index) => `
      <button class="sheet-sentence-card ${item.verified ? "" : "is-unverified"}" data-idx="${index}" type="button" role="option" aria-selected="false">
        <div class="sheet-card-header">
          <span class="sheet-badge ${item.verified ? "badge-verified" : "badge-unverified"}">
            ${this.escapeHtml(item.badge || (item.verified ? "\u0110\xE3 ki\u1EC3m duy\u1EC7t" : "Ch\u1EDD ki\u1EC3m duy\u1EC7t"))}
          </span>
          <span class="sheet-select-hint">Ch\u1ECDn c\xE2u \u2794</span>
        </div>
        <div class="sheet-vi-text">${this.escapeHtml(item.vi)}</div>
        <div class="sheet-hmong-text">${this.escapeHtml(item.hmong)}</div>
      </button>
    `).join("");
        }
        escapeHtml(value) {
          return String(value || "").replace(/[&<>"']/g, (char) => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
          })[char]);
        }
      };
    }
  });

  // js/components/BroadcastTab.js
  var BroadcastTab;
  var init_BroadcastTab = __esm({
    "js/components/BroadcastTab.js"() {
      init_strings();
      init_state();
      init_broadcastService();
      init_settingsService();
      init_broadcastPhrases();
      init_BottomSheet();
      BroadcastTab = class {
        constructor(containerElement) {
          this.container = containerElement;
          this.bottomSheet = null;
          this.isFullScreen = false;
          if (!broadcastService.getState().currentSentence) {
            broadcastService.setSentence(BROADCAST_PRESETS[0]);
          }
          this.render();
          this.bindEvents();
          broadcastService.subscribe((state) => {
            this.updateState(state);
          });
        }
        render() {
          this.container.innerHTML = `
      <div class="broadcast-viewport">
        <div class="wake-lock-status" id="bc-wake-status" role="status" hidden>
          <span class="wake-lock-status-dot" aria-hidden="true"></span>
          <span>M\xE0n h\xECnh \u0111ang \u0111\u01B0\u1EE3c gi\u1EEF s\xE1ng khi ph\xE1t loa</span>
        </div>

        <!-- a) Selected Sentence Picker Card -->
        <article class="broadcast-sentence-card">
          <div class="picker-head-row">
            <span class="picker-badge">${STRINGS.broadcast.cardTitle}</span>
            <button class="btn-change-sentence touch-target" id="btn-change-sentence" type="button">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                <polyline points="23 4 23 10 17 10"></polyline>
                <path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"></path>
              </svg>
              <span>${STRINGS.broadcast.changeSentenceBtn}</span>
            </button>
          </div>

          <div class="picker-vi-text" id="bc-view-vi">...</div>
          <div class="picker-hmong-text" id="bc-view-hmong">...</div>

          <div class="picker-unverified-alert" id="bc-unverified-warning" style="display: none;">
            \u26A0\uFE0F ${STRINGS.broadcast.unverifiedWarning}
          </div>
        </article>

        <!-- b) Repeat Controls -->
        <section class="broadcast-controls-card">
          <!-- Repeat Count Segmented Control -->
          <div class="control-row">
            <span class="control-label">${STRINGS.broadcast.repeatLabel}</span>
            <div class="segmented-control" role="group" aria-label="${STRINGS.broadcast.repeatLabel}">
              <button class="seg-btn" data-repeat="1" type="button">1</button>
              <button class="seg-btn active" data-repeat="3" type="button">3</button>
              <button class="seg-btn" data-repeat="5" type="button">5</button>
              <button class="seg-btn" data-repeat="10" type="button">10</button>
              <button class="seg-btn" data-repeat="-1" type="button">${STRINGS.broadcast.repeatInfinite}</button>
            </div>
          </div>

          <!-- Interval Gap Segmented Control -->
          <div class="control-row">
            <span class="control-label">${STRINGS.broadcast.intervalLabel}</span>
            <div class="segmented-control" role="group" aria-label="${STRINGS.broadcast.intervalLabel}">
              <button class="seg-btn" data-gap="2" type="button">2s</button>
              <button class="seg-btn active" data-gap="5" type="button">5s</button>
              <button class="seg-btn" data-gap="10" type="button">10s</button>
              <button class="seg-btn" data-gap="30" type="button">30s</button>
            </div>
          </div>
          <!-- Speed Rate Slider Row (Thanh k\xE9o ch\u1EC9nh t\u1ED1c \u0111\u1ED9 \u0111\u1ECDc) -->
          <div class="control-row-speed-slider" style="margin-top: 10px; padding: 4px 0;">
            <div class="setting-slider-header" style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px;">
              <span class="control-label" style="font-weight: 700; color: var(--navy); font-size: 13px;">T\u1ED1c \u0111\u1ED9 gi\u1ECDng \u0111\u1ECDc</span>
              <span class="setting-val-badge" id="bc-speed-display" style="font-size: 12px; font-weight: 800; color: var(--teal); background-color: var(--teal-light); padding: 2px 8px; border-radius: 999px;">0,85\xD7 (Chu\u1EA9n)</span>
            </div>
            <input
              class="setting-range-slider touch-target"
              id="slider-bc-speed"
              type="range"
              min="0.60"
              max="1.40"
              step="0.05"
              value="0.85"
              aria-label="T\u1ED1c \u0111\u1ED9 gi\u1ECDng \u0111\u1ECDc ph\xE1t loa"
              style="width: 100%; accent-color: var(--teal); cursor: pointer; margin: 4px 0 2px;"
            />
            <div style="display: flex; justify-content: space-between; font-size: 11px; color: var(--muted); padding: 0 2px;">
              <span>0.60\xD7 (Ch\u1EADm)</span>
              <span>0.85\xD7 (Chu\u1EA9n)</span>
              <span>1.00\xD7</span>
              <span>1.40\xD7 (Nhanh)</span>
            </div>
          </div>
        </section>

        <!-- c) Huge 96px Primary Broadcast Button -->
        <div class="broadcast-hero-cta">
          <button class="btn-huge-broadcast" id="btn-toggle-broadcast" type="button">
            <span class="cta-primary-text" id="bc-cta-text">${STRINGS.broadcast.btnPlay}</span>
            <span class="cta-status-sub" id="bc-status-sub">S\u1EB5n s\xE0ng ph\xE1t</span>
          </button>
          <div class="bc-timeout-warning" id="bc-timeout-note" style="display: none;">
            \u2139\uFE0F ${STRINGS.broadcast.timeoutNotice}
          </div>
        </div>

        <!-- Fullscreen Mode Trigger -->
        <button class="btn-open-fullscreen touch-target" id="btn-fullscreen-trigger" type="button">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
            <polyline points="15 3 21 3 21 9"></polyline>
            <polyline points="9 21 3 21 3 15"></polyline>
            <line x1="21" y1="3" x2="14" y2="10"></line>
            <line x1="3" y1="21" x2="10" y2="14"></line>
          </svg>
          <span>${STRINGS.broadcast.fullScreenBtn}</span>
        </button>

        <!-- f) Collapsible Broadcast Log -->
        <details class="broadcast-history-details">
          <summary class="history-summary-head">
            <span>${STRINGS.broadcast.historyTitle}</span>
            <button class="btn-clear-bc-log" id="btn-clear-bc-log" type="button">${STRINGS.broadcast.clearHistoryBtn}</button>
          </summary>
          <div class="history-log-items" id="bc-history-list">
            <!-- Log injected -->
          </div>
        </details>

      </div>

      <!-- Bottom Sheet Slot for Sentence Picker -->
      <div id="bottom-sheet-slot"></div>
      <!-- Full-screen Broadcast Modal -->
      <div class="fullscreen-broadcast-modal" id="bc-fullscreen-modal">
        <div class="fs-top-bar" style="display: flex; justify-content: space-between; align-items: center; width: 100%;">
          <button class="btn-exit-fullscreen touch-target" id="btn-exit-fullscreen" type="button" aria-label="${STRINGS.broadcast.exitFullScreen}">
            \u2715 ${STRINGS.broadcast.exitFullScreen}
          </button>
          <span class="fs-lang-badge" id="fs-lang-badge" style="font-size: 12px; font-weight: 700; color: #f0bd82; background: rgba(255,255,255,0.1); padding: 4px 10px; border-radius: 999px;">Ph\xE1t loa v\xF9ng cao</span>
        </div>

        <div class="fs-content-col">
          <div class="fs-vi-text" id="fs-view-vi">...</div>
          <div class="fs-hmong-text" id="fs-view-hmong">...</div>
          <div class="fs-status-label" id="fs-status-label">...</div>
        </div>

        <div class="fs-bottom-controls" style="width: 100%; display: flex; flex-direction: column; gap: 12px;">
          <!-- Speed Slider in Fullscreen -->
          <div style="background: rgba(255,255,255,0.08); padding: 10px 14px; border-radius: 14px; border: 1px solid rgba(255,255,255,0.12);">
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px;">
              <span style="font-size: 12px; color: #cbd5e1; font-weight: 600;">T\u1ED1c \u0111\u1ED9 \u0111\u1ECDc ph\xE1t loa</span>
              <span id="fs-speed-display" style="font-size: 12px; font-weight: 800; color: #f0bd82;">0.85\xD7</span>
            </div>
            <input type="range" id="slider-fs-speed" min="0.60" max="1.40" step="0.05" value="0.85" style="width: 100%; accent-color: #b65e48; cursor: pointer;">
          </div>

          <button class="btn-fs-huge-stop" id="btn-fs-huge-stop" type="button">
            ${STRINGS.broadcast.btnPlay}
          </button>
        </div>
      </div>
    `;
          const sheetSlot = this.container.querySelector("#bottom-sheet-slot");
          this.bottomSheet = new BottomSheet(sheetSlot);
          this.updateState(broadcastService.getState());
        }
        bindEvents() {
          const changeBtn = this.container.querySelector("#btn-change-sentence");
          const toggleBtn = this.container.querySelector("#btn-toggle-broadcast");
          const settingsLink = this.container.querySelector("#btn-goto-settings");
          const fsTrigger = this.container.querySelector("#btn-fullscreen-trigger");
          const fsClose = this.container.querySelector("#btn-exit-fullscreen");
          const fsStop = this.container.querySelector("#btn-fs-huge-stop");
          const clearLogBtn = this.container.querySelector("#btn-clear-bc-log");
          changeBtn.addEventListener("click", () => {
            this.bottomSheet.open();
          });
          toggleBtn.addEventListener("click", () => {
            const state = broadcastService.getState();
            if (state.isPlaying) {
              broadcastService.stop("USER_TOGGLE");
            } else {
              try {
                broadcastService.start();
              } catch (e) {
                alert(STRINGS.broadcast.unverifiedWarning);
              }
            }
          });
          if (settingsLink) {
            settingsLink.addEventListener("click", () => {
              if (window.__monglinkApp) {
                window.__monglinkApp.switchTab("settings");
              }
            });
          }
          this.container.querySelectorAll("[data-speed]").forEach((btn) => {
            btn.addEventListener("click", () => {
              const speed = parseFloat(btn.dataset.speed);
              broadcastService.setSpeechRate(speed);
              this.container.querySelectorAll("[data-speed]").forEach((b) => b.classList.toggle("active", b === btn));
            });
          });
          this.container.querySelectorAll("[data-repeat]").forEach((btn) => {
            btn.addEventListener("click", () => {
              const count = parseInt(btn.dataset.repeat, 10);
              broadcastService.setRepeatCount(count);
              this.container.querySelectorAll("[data-repeat]").forEach((b) => b.classList.toggle("active", b === btn));
            });
          });
          this.container.querySelectorAll("[data-gap]").forEach((btn) => {
            btn.addEventListener("click", () => {
              const gap = parseInt(btn.dataset.gap, 10);
              broadcastService.setGapSeconds(gap);
              this.container.querySelectorAll("[data-gap]").forEach((b) => b.classList.toggle("active", b === btn));
            });
          });
          fsTrigger.addEventListener("click", () => {
            this.openFullScreen();
          });
          fsClose.addEventListener("click", () => {
            this.closeFullScreen();
          });
          if (fsStop) {
            fsStop.addEventListener("click", () => {
              const state = broadcastService.getState();
              if (state.isPlaying) {
                broadcastService.stop("FS_STOP");
              } else {
                try {
                  broadcastService.start();
                } catch (e) {
                  alert(STRINGS.broadcast.unverifiedWarning);
                }
              }
            });
          }
          const speedSlider = this.container.querySelector("#slider-bc-speed");
          const speedDisplay = this.container.querySelector("#bc-speed-display");
          const fsSpeedSlider = this.container.querySelector("#slider-fs-speed");
          const fsSpeedDisplay = this.container.querySelector("#fs-speed-display");
          if (speedSlider) {
            speedSlider.addEventListener("input", (e) => {
              const val = parseFloat(e.target.value);
              broadcastService.setSpeechRate(val);
              if (fsSpeedSlider) fsSpeedSlider.value = val;
              const txt = `${val.toFixed(2)}\xD7`;
              if (speedDisplay) speedDisplay.textContent = txt;
              if (fsSpeedDisplay) fsSpeedDisplay.textContent = txt;
            });
          }
          if (fsSpeedSlider) {
            fsSpeedSlider.addEventListener("input", (e) => {
              const val = parseFloat(e.target.value);
              broadcastService.setSpeechRate(val);
              if (speedSlider) speedSlider.value = val;
              const txt = `${val.toFixed(2)}\xD7`;
              if (speedDisplay) speedDisplay.textContent = txt;
              if (fsSpeedDisplay) fsSpeedDisplay.textContent = txt;
            });
          }
          clearLogBtn.addEventListener("click", (e) => {
            e.stopPropagation();
            broadcastService.clearHistory();
          });
        }
        openFullScreen() {
          const modal = this.container.querySelector("#bc-fullscreen-modal");
          modal.classList.add("open");
          this.isFullScreen = true;
          this.updateFullScreenContent(broadcastService.getState());
        }
        closeFullScreen() {
          const modal = this.container.querySelector("#bc-fullscreen-modal");
          modal.classList.remove("open");
          this.isFullScreen = false;
        }
        updateState(state) {
          const viEl = this.container.querySelector("#bc-view-vi");
          const hmongEl = this.container.querySelector("#bc-view-hmong");
          const unverifiedWarn = this.container.querySelector("#bc-unverified-warning");
          const toggleBtn = this.container.querySelector("#btn-toggle-broadcast");
          const ctaText = this.container.querySelector("#bc-cta-text");
          const statusSub = this.container.querySelector("#bc-status-sub");
          const timeoutNote = this.container.querySelector("#bc-timeout-note");
          const speedNote = this.container.querySelector("#bc-speed-note");
          const wakeStatus = this.container.querySelector("#bc-wake-status");
          const historyList = this.container.querySelector("#bc-history-list");
          const speedSlider = this.container.querySelector("#slider-bc-speed");
          const speedDisplay = this.container.querySelector("#bc-speed-display");
          const currentRate = state.speechRate || settingsService.getSettings().speechRate || 0.85;
          if (speedSlider && Math.abs(parseFloat(speedSlider.value) - currentRate) > 0.02) {
            speedSlider.value = currentRate;
          }
          if (speedDisplay) {
            speedDisplay.textContent = `${Number(currentRate).toLocaleString("vi-VN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}\xD7`;
          }
          if (wakeStatus) wakeStatus.hidden = !(state.isPlaying && settingsService.getSettings().keepScreenOn);
          if (state.currentSentence) {
            viEl.textContent = state.currentSentence.vi;
            hmongEl.textContent = state.currentSentence.hmong;
            const isUnverified = state.currentSentence.verified === false;
            unverifiedWarn.style.display = isUnverified ? "block" : "none";
            if (isUnverified) {
              if (toggleBtn) toggleBtn.disabled = true;
              if (toggleBtn) toggleBtn.classList.add("disabled");
            } else {
              if (toggleBtn) toggleBtn.disabled = false;
              if (toggleBtn) toggleBtn.classList.remove("disabled");
            }
          } else {
            viEl.textContent = STRINGS.broadcast.emptySentence;
            hmongEl.textContent = "";
            if (toggleBtn) toggleBtn.disabled = true;
          }
          if (state.isPlaying) {
            toggleBtn.classList.add("playing");
            ctaText.textContent = STRINGS.broadcast.btnStop;
            if (state.isSpeaking) {
              if (state.repeatCount === -1) {
                statusSub.textContent = STRINGS.broadcast.statusPlayingInfinite(state.currentIteration);
              } else {
                statusSub.textContent = STRINGS.broadcast.statusPlaying(state.currentIteration, state.repeatCount);
              }
            } else if (state.countdown > 0) {
              statusSub.textContent = STRINGS.broadcast.statusWaiting(state.countdown);
            }
            timeoutNote.style.display = state.repeatCount === -1 ? "block" : "none";
          } else {
            toggleBtn.classList.remove("playing");
            ctaText.textContent = STRINGS.broadcast.btnPlay;
            statusSub.textContent = "S\u1EB5n s\xE0ng ph\xE1t";
            timeoutNote.style.display = "none";
          }
          if (historyList) {
            if (state.history.length === 0) {
              historyList.innerHTML = `<div style="color: var(--muted); padding: 8px 0; font-size: 13px;">${STRINGS.broadcast.emptyHistory}</div>`;
            } else {
              historyList.innerHTML = state.history.map((item) => `
          <div class="bc-history-item">
            <div class="bc-hist-head">
              <span class="bc-hist-time">${item.time}</span>
              <span class="bc-hist-count">\u0110\xE3 ph\xE1t ${item.playedTimes} l\u1EA7n</span>
            </div>
            <div class="bc-hist-text">${item.sentenceHmong}</div>
          </div>
        `).join("");
            }
          }
          if (this.isFullScreen) {
            this.updateFullScreenContent(state);
          }
        }
        updateFullScreenContent(state) {
          const fsVi = this.container.querySelector("#fs-view-vi");
          const fsHmong = this.container.querySelector("#fs-view-hmong");
          const fsStatus = this.container.querySelector("#fs-status-label");
          const fsStop = this.container.querySelector("#btn-fs-huge-stop");
          const fsSpeedSlider = this.container.querySelector("#slider-fs-speed");
          const fsSpeedDisplay = this.container.querySelector("#fs-speed-display");
          if (state.currentSentence) {
            if (fsVi) fsVi.textContent = state.currentSentence.vi;
            if (fsHmong) fsHmong.textContent = state.currentSentence.hmong;
          }
          const currentRate = state.speechRate || settingsService.getSettings().speechRate || 0.85;
          if (fsSpeedSlider && Math.abs(parseFloat(fsSpeedSlider.value) - currentRate) > 0.02) {
            fsSpeedSlider.value = currentRate;
          }
          if (fsSpeedDisplay) {
            fsSpeedDisplay.textContent = `${Number(currentRate).toLocaleString("vi-VN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}\xD7`;
          }
          if (state.isPlaying) {
            if (fsStop) {
              fsStop.textContent = STRINGS.broadcast.btnStop;
              fsStop.style.backgroundColor = "#a84739";
              fsStop.style.color = "#FFFFFF";
            }
            if (state.isSpeaking) {
              if (fsStatus) {
                fsStatus.textContent = state.repeatCount === -1 ? STRINGS.broadcast.statusPlayingInfinite(state.currentIteration) : STRINGS.broadcast.statusPlaying(state.currentIteration, state.repeatCount);
                fsStatus.style.background = "rgba(22, 140, 131, 0.4)";
                fsStatus.style.color = "#FFFFFF";
              }
            } else if (state.countdown > 0) {
              if (fsStatus) {
                fsStatus.textContent = STRINGS.broadcast.statusWaiting(state.countdown);
                fsStatus.style.background = "rgba(233, 162, 59, 0.3)";
                fsStatus.style.color = "#FEF3C7";
              }
            }
          } else {
            if (fsStop) {
              fsStop.textContent = STRINGS.broadcast.btnPlay;
              fsStop.style.backgroundColor = "var(--teal)";
              fsStop.style.color = "#FFFFFF";
            }
            if (fsStatus) {
              fsStatus.textContent = "\u23F8\uFE0F \u0110\xE3 d\u1EEBng ph\xE1t \xB7 S\u1EB5n s\xE0ng";
              fsStatus.style.background = "rgba(255, 255, 255, 0.15)";
              fsStatus.style.color = "#E2E8F0";
            }
          }
        }
      };
    }
  });

  // js/components/SettingsTab.js
  var SettingsTab;
  var init_SettingsTab = __esm({
    "js/components/SettingsTab.js"() {
      init_strings();
      init_state();
      init_settingsService();
      init_broadcastService();
      init_translatorService();
      SettingsTab = class {
        constructor(containerElement) {
          this.container = containerElement;
          this.render();
          this.bindEvents();
        }
        render() {
          const s = settingsService.getSettings();
          const rateLabel = settingsService.getSpeechRateLabel(s.speechRate);
          const rateValue = Number(s.speechRate).toLocaleString("vi-VN", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
          this.container.innerHTML = `
      <div class="settings-viewport">

        <!-- 1. Gi\u1ECDng \u0111\u1ECDc & T\u1ED1c \u0111\u1ED9 -->
        <section class="settings-card" aria-labelledby="head-speech">
          <h2 class="settings-group-title" id="head-speech">${STRINGS.settings.groupSpeech}</h2>
          
          <div class="setting-item-col">
            <div class="setting-slider-header">
              <span class="setting-label">${STRINGS.settings.speechRateLabel}</span>
              <span class="setting-val-badge" id="speech-rate-display">
                ${rateLabel} \xB7 ${rateValue}\xD7
              </span>
            </div>
            <input type="range" class="setting-range-slider" id="slider-speech-rate"
              min="0.6" max="1.2" step="0.05" value="${s.speechRate}"
              aria-label="${STRINGS.settings.speechRateLabel}">
          </div>

          <button class="btn-test-speech touch-target" id="btn-test-speech" type="button">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
              <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon>
              <path d="M15.54 8.46a5 5 0 0 1 0 7.07M19.07 4.93a10 10 0 0 1 0 14.14"></path>
            </svg>
            <span>${STRINGS.settings.testSpeechBtn}</span>
          </button>
          <p class="visually-hidden" id="test-speech-note" role="status" aria-live="polite"></p>
        </section>

        <!-- 2. C\u1EE1 ch\u1EEF & Live Preview -->
        <section class="settings-card" aria-labelledby="head-font">
          <h2 class="settings-group-title" id="head-font">${STRINGS.settings.groupFont}</h2>

          <div class="font-scale-control" role="group" aria-label="${STRINGS.settings.groupFont}">
            <button class="font-btn ${s.fontScale === "sm" ? "active" : ""}" data-scale="sm" type="button">
              ${STRINGS.settings.fontSm}
            </button>
            <button class="font-btn ${s.fontScale === "md" ? "active" : ""}" data-scale="md" type="button">
              ${STRINGS.settings.fontMd}
            </button>
            <button class="font-btn ${s.fontScale === "lg" ? "active" : ""}" data-scale="lg" type="button">
              ${STRINGS.settings.fontLg}
            </button>
            <button class="font-btn ${s.fontScale === "xl" ? "active" : ""}" data-scale="xl" type="button">
              ${STRINGS.settings.fontXl}
            </button>
          </div>

          <!-- Live Preview Card -->
          <div class="font-live-preview-box">
            <div class="preview-box-label">${STRINGS.settings.previewTitle}</div>
            
            <!-- Sample chat bubble -->
            <div class="chat-row officer" style="margin-bottom: 8px;">
              <div class="bubble" style="width: 100%;">
                <div class="bubble-original">${STRINGS.settings.previewBubbleOriginal}</div>
                <div class="bubble-translation is-hmong">${STRINGS.settings.previewBubbleTranslation}</div>
              </div>
            </div>

            <!-- Sample dictionary card -->
            <div class="dict-card" style="cursor: default; pointer-events: none;">
              <div class="dict-term-vi">${STRINGS.settings.previewDictVi}</div>
              <div class="dict-term-hmong">${STRINGS.settings.previewDictHmong}</div>
            </div>
          </div>
        </section>

        <!-- 3. Hi\u1EC3n th\u1ECB & Ngu\u1ED3n \u0111i\u1EC7n -->
        <section class="settings-card" aria-labelledby="head-display">
          <h2 class="settings-group-title" id="head-display">${STRINGS.settings.groupDisplay}</h2>

          <label class="toggle-setting-row" for="chk-contrast">
            <div class="toggle-text-col">
              <span class="setting-label">${STRINGS.settings.highContrastLabel}</span>
              <span class="setting-desc">${STRINGS.settings.highContrastDesc}</span>
            </div>
            <input type="checkbox" class="toggle-switch-input" id="chk-contrast" ${s.highContrast ? "checked" : ""}>
            <span class="toggle-switch-slider"></span>
          </label>

          <label class="toggle-setting-row" for="chk-wakelock">
            <div class="toggle-text-col">
              <span class="setting-label">${STRINGS.settings.wakeLockLabel}</span>
              <span class="setting-desc">${STRINGS.settings.wakeLockDesc}</span>
            </div>
            <input type="checkbox" class="toggle-switch-input" id="chk-wakelock" ${s.keepScreenOn ? "checked" : ""}>
            <span class="toggle-switch-slider"></span>
          </label>
        </section>

        <!-- 4. Thao t\xE1c & Ph\u1EA3n h\u1ED3i -->
        <section class="settings-card" aria-labelledby="head-behavior">
          <h2 class="settings-group-title" id="head-behavior">${STRINGS.settings.groupBehavior}</h2>

          <label class="toggle-setting-row" for="chk-haptics">
            <div class="toggle-text-col">
              <span class="setting-label">${STRINGS.settings.hapticsLabel}</span>
              <span class="setting-desc">${STRINGS.settings.hapticsDesc}</span>
            </div>
            <input type="checkbox" class="toggle-switch-input" id="chk-haptics" ${s.haptics ? "checked" : ""}>
            <span class="toggle-switch-slider"></span>
          </label>
        </section>

        <!-- 6. D\u1EEF li\u1EC7u thi\u1EBFt b\u1ECB -->
        <section class="settings-card" aria-labelledby="head-data">
          <h2 class="settings-group-title" id="head-data">${STRINGS.settings.groupData}</h2>

          <div class="data-actions-col">
            <button class="btn-data-action touch-target" id="btn-clear-chat-settings" type="button">
              ${STRINGS.settings.clearChatBtn}
            </button>
            <button class="btn-data-action touch-target" id="btn-clear-bc-settings" type="button">
              ${STRINGS.settings.clearBroadcastBtn}
            </button>
            <button class="btn-data-action danger touch-target" id="btn-reset-settings" type="button">
              ${STRINGS.settings.resetSettingsBtn}
            </button>
          </div>
        </section>

        <!-- 7. Gi\u1EDBi thi\u1EC7u \u1EE9ng d\u1EE5ng -->
        <section class="settings-card about-card" aria-labelledby="head-about">
          <h2 class="settings-group-title" id="head-about">${STRINGS.settings.groupAbout}</h2>
          <div class="about-app-name">${STRINGS.settings.aboutApp}</div>
          <div class="about-version">${STRINGS.settings.aboutVersion}</div>
          <div class="about-offline-note">${STRINGS.settings.aboutOfflineNote}</div>
        </section>

      </div>

      <!-- Action Confirmation Modals -->
      <div class="modal-overlay" id="modal-settings-confirm">
        <div class="modal-dialog">
          <h2 class="modal-dialog-title" id="modal-settings-title">X\xE1c nh\u1EADn</h2>
          <p class="modal-dialog-desc" id="modal-settings-desc">N\u1ED9i dung</p>
          <div class="modal-actions-row">
            <button class="btn-modal-cancel touch-target" id="btn-settings-cancel" type="button">
              ${STRINGS.modal.cancel}
            </button>
            <button class="btn-modal-confirm-danger touch-target" id="btn-settings-confirm" type="button">
              Th\u1EF1c hi\u1EC7n
            </button>
          </div>
        </div>
      </div>
    `;
        }
        bindEvents() {
          const slider = this.container.querySelector("#slider-speech-rate");
          const rateDisplay = this.container.querySelector("#speech-rate-display");
          const testSpeechBtn = this.container.querySelector("#btn-test-speech");
          const fontBtns = this.container.querySelectorAll("[data-scale]");
          const contrastChk = this.container.querySelector("#chk-contrast");
          const wakeChk = this.container.querySelector("#chk-wakelock");
          const hapticsChk = this.container.querySelector("#chk-haptics");
          const clearChatBtn = this.container.querySelector("#btn-clear-chat-settings");
          const clearBcBtn = this.container.querySelector("#btn-clear-bc-settings");
          const resetBtn = this.container.querySelector("#btn-reset-settings");
          slider.addEventListener("input", (e) => {
            const val = parseFloat(e.target.value);
            const label = settingsService.getSpeechRateLabel(val);
            rateDisplay.textContent = `${label} \xB7 ${val.toLocaleString("vi-VN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}\xD7`;
            settingsService.saveSettings({ speechRate: val });
          });
          testSpeechBtn.addEventListener("click", async () => {
            const speechNote = this.container.querySelector("#test-speech-note");
            if (!window.AndroidLlama) {
              const browserVoice = window.speechSynthesis?.getVoices().find(
                (voice) => /^vi(?:[-_]|$)/i.test(voice.lang)
              );
              if (!browserVoice) {
                speechNote.textContent = "Tr\xECnh duy\u1EC7t ch\u01B0a c\xF3 gi\u1ECDng ti\u1EBFng Vi\u1EC7t. C\xE0i th\xEAm gi\u1ECDng ti\u1EBFng Vi\u1EC7t ho\u1EB7c th\u1EED n\xFAt n\xE0y trong APK Android.";
                return;
              }
              speechNote.textContent = `B\u1EA3n web \u0111ang d\xF9ng gi\u1ECDng: ${browserVoice.name}.`;
            }
            testSpeechBtn.disabled = true;
            await translatorService.speak(STRINGS.settings.testSpeechSample, "vi-VN");
            testSpeechBtn.disabled = false;
          });
          fontBtns.forEach((btn) => {
            btn.addEventListener("click", () => {
              const scale = btn.dataset.scale;
              fontBtns.forEach((b) => b.classList.toggle("active", b === btn));
              settingsService.saveSettings({ fontScale: scale });
            });
          });
          contrastChk.addEventListener("change", (e) => {
            settingsService.saveSettings({ highContrast: e.target.checked });
          });
          wakeChk.addEventListener("change", (e) => {
            settingsService.saveSettings({ keepScreenOn: e.target.checked });
            if (broadcastService.getState().isPlaying) {
              if (e.target.checked) broadcastService.acquireWakeLock();
              else broadcastService.releaseWakeLock();
              broadcastService.notify();
            }
          });
          hapticsChk.addEventListener("change", (e) => {
            settingsService.saveSettings({ haptics: e.target.checked });
          });
          const rescanBtn = this.container.querySelector("#btn-rescan-model");
          if (rescanBtn) {
            rescanBtn.addEventListener("click", () => {
              if (window.AndroidLlama && window.AndroidLlama.rescan) {
                window.AndroidLlama.rescan();
                rescanBtn.textContent = "\u23F3 \u0110ang qu\xE9t...";
                setTimeout(() => {
                  rescanBtn.textContent = "\u{1F504} Qu\xE9t l\u1EA1i Download";
                }, 2e3);
              } else {
                alert("Tr\u1EA1ng th\xE1i m\xF4 h\xECnh ngo\u1EA1i tuy\u1EBFn ch\u1EC9 c\xF3 tr\xEAn \u1EE9ng d\u1EE5ng Android.");
              }
            });
          }
          const permBtn = this.container.querySelector("#btn-request-storage-perm");
          if (permBtn) {
            permBtn.addEventListener("click", () => {
              if (window.AndroidLlama && window.AndroidLlama.openPermissionSettings) {
                window.AndroidLlama.openPermissionSettings();
              } else {
                alert("Ch\u1EE9c n\u0103ng n\xE0y d\xF9ng tr\xEAn \u0111i\u1EC7n tho\u1EA1i Android \u0111\u1EC3 m\u1EDF m\u1EE5c C\xE0i \u0111\u1EB7t quy\u1EC1n b\u1ED9 nh\u1EDB.");
              }
            });
          }
          this.pollEngineStatus();
          clearChatBtn.addEventListener("click", () => {
            this.showConfirmDialog(
              STRINGS.modal.clearTitle,
              STRINGS.modal.clearDesc,
              () => store.clearMessages()
            );
          });
          clearBcBtn.addEventListener("click", () => {
            this.showConfirmDialog(
              STRINGS.modal.clearBroadcastTitle,
              STRINGS.modal.clearBroadcastDesc,
              () => broadcastService.clearHistory()
            );
          });
          resetBtn.addEventListener("click", () => {
            this.showConfirmDialog(
              STRINGS.modal.resetSettingsTitle,
              STRINGS.modal.resetSettingsDesc,
              () => {
                settingsService.resetDefaults();
                this.render();
                this.bindEvents();
              }
            );
          });
        }
        showConfirmDialog(title, desc, onConfirm) {
          const modal = this.container.querySelector("#modal-settings-confirm");
          const titleEl = modal.querySelector("#modal-settings-title");
          const descEl = modal.querySelector("#modal-settings-desc");
          const cancelBtn = modal.querySelector("#btn-settings-cancel");
          const confirmBtn = modal.querySelector("#btn-settings-confirm");
          titleEl.textContent = title;
          descEl.textContent = desc;
          modal.classList.add("open");
          const handleCancel = () => {
            modal.classList.remove("open");
            cleanup();
          };
          const handleConfirm = () => {
            modal.classList.remove("open");
            cleanup();
            if (onConfirm) onConfirm();
          };
          const cleanup = () => {
            cancelBtn.removeEventListener("click", handleCancel);
            confirmBtn.removeEventListener("click", handleConfirm);
          };
          cancelBtn.addEventListener("click", handleCancel);
          confirmBtn.addEventListener("click", handleConfirm);
        }
        pollEngineStatus() {
          if (this.pollIntervalId) {
            clearInterval(this.pollIntervalId);
            this.pollIntervalId = null;
          }
          const updateUI = () => {
            const badge = this.container.querySelector("#ai-engine-status-badge");
            const text = this.container.querySelector("#ai-engine-status-text");
            if (!badge || !text) return;
            if (window.AndroidLlama) {
              const isReady = window.AndroidLlama.isAiReady ? window.AndroidLlama.isAiReady() : window.AndroidLlama.isRunning ? window.AndroidLlama.isRunning() : false;
              const status = window.AndroidLlama.getAiOverallStatus ? window.AndroidLlama.getAiOverallStatus() : window.AndroidLlama.getStatus ? window.AndroidLlama.getStatus() : "\u0110ang x\u1EED l\xFD";
              text.textContent = status;
              if (isReady) {
                badge.textContent = "\u{1F7E2} \u0110ang ch\u1EA1y";
                badge.style.background = "#DCFCE7";
                badge.style.color = "#166534";
              } else if (status.includes("t\xECm th\u1EA5y") || status.includes("Vui l\xF2ng") || status.includes("L\u1ED7i")) {
                badge.textContent = "\u{1F534} C\u1EA7n ki\u1EC3m tra";
                badge.style.background = "#FEE2E2";
                badge.style.color = "#991B1B";
              } else {
                badge.textContent = "\u{1F7E1} \u0110ang kh\u1EDFi t\u1EA1o";
                badge.style.background = "#FEF3C7";
                badge.style.color = "#92400E";
              }
            } else {
              badge.textContent = "Ch\u1EC9 c\xF3 tr\xEAn Android";
              badge.style.background = "var(--bg)";
              badge.style.color = "var(--muted)";
              text.textContent = "AI ch\u1EA1y ho\xE0n to\xE0n tr\xEAn m\xF4 h\xECnh \u0111\xE3 t\xEDch h\u1EE3p trong \u1EE9ng d\u1EE5ng Android.";
            }
          };
          updateUI();
          this.pollIntervalId = setInterval(updateUI, 2500);
        }
      };
    }
  });

  // js/components/MiniPlayerBar.js
  var MiniPlayerBar;
  var init_MiniPlayerBar = __esm({
    "js/components/MiniPlayerBar.js"() {
      init_strings();
      init_state();
      init_broadcastService();
      MiniPlayerBar = class {
        constructor(containerElement) {
          this.container = containerElement;
          this.render();
          this.bindEvents();
          broadcastService.subscribe((state) => {
            this.update(state);
          });
        }
        render() {
          this.container.className = "mini-player-bar";
          this.container.innerHTML = `
      <div class="mini-player-info" id="mini-player-clickable" role="button" tabindex="0" title="Nh\u1EA5n \u0111\u1EC3 m\u1EDF th\u1EBB Ph\xE1t loa">
        <svg class="mini-speaker-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon>
          <path d="M15.54 8.46a5 5 0 0 1 0 7.07"></path>
          <path d="M19.07 4.93a10 10 0 0 1 0 14.14"></path>
        </svg>
        <div class="mini-player-text-col">
          <span class="mini-player-title">${STRINGS.miniPlayer.playingTitle}</span>
          <span class="mini-player-sentence" id="mini-sentence-text">...</span>
        </div>
      </div>

      <button class="btn-mini-stop touch-target" id="btn-mini-stop" type="button" aria-label="${STRINGS.miniPlayer.stopBtn}">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
          <rect x="4" y="4" width="16" height="16" rx="2"></rect>
        </svg>
        <span>${STRINGS.miniPlayer.stopBtn}</span>
      </button>
    `;
        }
        bindEvents() {
          const stopBtn = this.container.querySelector("#btn-mini-stop");
          const clickable = this.container.querySelector("#mini-player-clickable");
          stopBtn.addEventListener("click", (e) => {
            e.stopPropagation();
            broadcastService.stop("USER_MINI_BAR");
          });
          clickable.addEventListener("click", () => {
            if (window.__monglinkApp) {
              window.__monglinkApp.switchTab("broadcast");
            }
          });
        }
        update(state) {
          if (state.isPlaying && state.currentSentence) {
            this.container.classList.add("visible");
            const textEl = this.container.querySelector("#mini-sentence-text");
            textEl.textContent = state.currentSentence.hmong || state.currentSentence.vi;
          } else {
            this.container.classList.remove("visible");
          }
        }
      };
    }
  });

  // js/main.js
  var require_main = __commonJS({
    "js/main.js"() {
      init_strings();
      init_state();
      init_ChatTab();
      init_DictionaryTab();
      init_BroadcastTab();
      init_SettingsTab();
      init_MiniPlayerBar();
      var App = class {
        constructor() {
          this.chatTab = null;
          this.dictTab = null;
          this.broadcastTab = null;
          this.settingsTab = null;
          this.miniPlayer = null;
          this.init();
        }
        init() {
          try {
            this.renderHeader();
            this.renderTabs();
            this.renderMiniPlayer();
            this.renderBottomNav();
            this.renderClearModal();
            this.bindGlobalEvents();
            this.registerServiceWorker();
            this.switchTab("chat");
          } catch (e) {
            console.error("[App Init Error]", e);
          } finally {
            this.dismissBootstrapScreen();
          }
        }
        dismissBootstrapScreen() {
          const screen = document.getElementById("app-bootstrap-screen");
          if (!screen) return;
          const wait = Math.max(0, (window.__loibanSplashUntil || 0) - Date.now());
          setTimeout(() => requestAnimationFrame(() => {
            screen.classList.add("is-hidden");
            screen.setAttribute("aria-hidden", "true");
            setTimeout(() => screen.remove(), 280);
          }), wait);
        }
        renderHeader() {
          const headerEl = document.getElementById("app-header");
          headerEl.className = "app-header";
          headerEl.innerHTML = `
      <div class="header-brand">
        <img src="logo_loi_ban.png" class="header-app-logo" alt="L\u1EDDi B\u1EA3n">
        <h1 class="header-title">${STRINGS.appTitle || STRINGS.app?.name || "L\u1EDDi B\u1EA3n"}</h1>
      </div>
      <div class="header-actions">
        <div class="sponsor-brand-logo" title="Nh\xE0 t\xE0i tr\u1EE3 Data for Life" aria-label="Nh\xE0 t\xE0i tr\u1EE3 Data for Life"></div>
      </div>
    `;
        }
        renderTabs() {
          const chatContainer = document.getElementById("tab-chat-content");
          const dictContainer = document.getElementById("tab-dict-content");
          const broadcastContainer = document.getElementById("tab-broadcast-content");
          const settingsContainer = document.getElementById("tab-settings-content");
          this.chatTab = new ChatTab(chatContainer);
          this.dictTab = new DictionaryTab(dictContainer);
          this.broadcastTab = new BroadcastTab(broadcastContainer);
          this.settingsTab = new SettingsTab(settingsContainer);
        }
        renderMiniPlayer() {
          const miniSlot = document.getElementById("mini-player-slot");
          this.miniPlayer = new MiniPlayerBar(miniSlot);
        }
        renderBottomNav() {
          const navEl = document.getElementById("bottom-nav");
          navEl.className = "bottom-nav four-tabs";
          navEl.setAttribute("role", "tablist");
          navEl.setAttribute("aria-label", "\u0110i\u1EC1u h\u01B0\u1EDBng ch\u1EE9c n\u0103ng 4 th\u1EBB");
          navEl.innerHTML = `
      <!-- Tab 1: H\u1ED9i tho\u1EA1i (Mic icon) -->
      <button class="nav-item active touch-target" id="nav-btn-chat" type="button" role="tab" aria-selected="true" aria-controls="tab-chat-content">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"></path>
          <path d="M19 10v2a7 7 0 0 1-14 0v-2"></path>
          <line x1="12" y1="19" x2="12" y2="22"></line>
        </svg>
        <span>${STRINGS.tabs.chat}</span>
      </button>

      <!-- Tab 2: T\u1EEB \u0111i\u1EC3n (Book icon) -->
      <button class="nav-item touch-target" id="nav-btn-dict" type="button" role="tab" aria-selected="false" aria-controls="tab-dict-content">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"></path>
          <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"></path>
        </svg>
        <span>${STRINGS.tabs.dictionary}</span>
      </button>

      <!-- Tab 3: Ph\xE1t loa (Megaphone icon) -->
      <button class="nav-item touch-target" id="nav-btn-broadcast" type="button" role="tab" aria-selected="false" aria-controls="tab-broadcast-content">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon>
          <path d="M15.54 8.46a5 5 0 0 1 0 7.07"></path>
          <path d="M19.07 4.93a10 10 0 0 1 0 14.14"></path>
        </svg>
        <span>${STRINGS.tabs.broadcast}</span>
      </button>

      <!-- Tab 4: C\xE0i \u0111\u1EB7t (Sliders icon) -->
      <button class="nav-item touch-target" id="nav-btn-settings" type="button" role="tab" aria-selected="false" aria-controls="tab-settings-content">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <line x1="4" y1="21" x2="4" y2="14"></line>
          <line x1="4" y1="10" x2="4" y2="3"></line>
          <line x1="12" y1="21" x2="12" y2="12"></line>
          <line x1="12" y1="8" x2="12" y2="3"></line>
          <line x1="20" y1="21" x2="20" y2="16"></line>
          <line x1="20" y1="12" x2="20" y2="3"></line>
          <line x1="1" y1="14" x2="7" y2="14"></line>
          <line x1="9" y1="8" x2="15" y2="8"></line>
          <line x1="17" y1="16" x2="23" y2="16"></line>
        </svg>
        <span>${STRINGS.tabs.settings}</span>
      </button>
    `;
          document.getElementById("nav-btn-chat").addEventListener("click", () => this.switchTab("chat"));
          document.getElementById("nav-btn-dict").addEventListener("click", () => this.switchTab("dictionary"));
          document.getElementById("nav-btn-broadcast").addEventListener("click", () => this.switchTab("broadcast"));
          document.getElementById("nav-btn-settings").addEventListener("click", () => this.switchTab("settings"));
        }
        switchTab(tabKey) {
          store.setState({ currentTab: tabKey });
          const tabs = {
            chat: { container: document.getElementById("tab-chat-content"), btn: document.getElementById("nav-btn-chat") },
            dictionary: { container: document.getElementById("tab-dict-content"), btn: document.getElementById("nav-btn-dict") },
            broadcast: { container: document.getElementById("tab-broadcast-content"), btn: document.getElementById("nav-btn-broadcast") },
            settings: { container: document.getElementById("tab-settings-content"), btn: document.getElementById("nav-btn-settings") }
          };
          Object.keys(tabs).forEach((key) => {
            const isCurrent = key === tabKey;
            const item = tabs[key];
            if (item && item.container && item.btn) {
              item.container.classList.toggle("active", isCurrent);
              item.btn.classList.toggle("active", isCurrent);
              item.btn.setAttribute("aria-selected", isCurrent);
            }
          });
        }
        renderClearModal() {
          const modalEl = document.getElementById("modal-clear-history");
          modalEl.className = "modal-overlay";
          modalEl.setAttribute("role", "dialog");
          modalEl.setAttribute("aria-modal", "true");
          modalEl.setAttribute("aria-labelledby", "modal-clear-title");
          modalEl.innerHTML = `
      <div class="modal-dialog">
        <h2 class="modal-dialog-title" id="modal-clear-title">${STRINGS.modal.clearTitle}</h2>
        <p class="modal-dialog-desc">${STRINGS.modal.clearDesc}</p>
        <div class="modal-actions-row">
          <button class="btn-modal-cancel touch-target" id="btn-cancel-clear" type="button">
            ${STRINGS.modal.cancel}
          </button>
          <button class="btn-modal-confirm-danger touch-target" id="btn-confirm-clear" type="button">
            ${STRINGS.modal.confirmClear}
          </button>
        </div>
      </div>
    `;
          document.getElementById("btn-cancel-clear").addEventListener("click", () => this.closeModal());
          document.getElementById("btn-confirm-clear").addEventListener("click", () => {
            store.clearMessages();
            this.closeModal();
          });
          modalEl.addEventListener("click", (e) => {
            if (e.target === modalEl) this.closeModal();
          });
        }
        openModal() {
          const modalEl = document.getElementById("modal-clear-history");
          modalEl.classList.add("open");
        }
        closeModal() {
          const modalEl = document.getElementById("modal-clear-history");
          modalEl.classList.remove("open");
        }
        bindGlobalEvents() {
          window.addEventListener("keydown", (e) => {
            if (e.key === "Escape") {
              this.closeModal();
            }
          });
        }
        registerServiceWorker() {
          if ("serviceWorker" in navigator) {
            window.addEventListener("load", () => {
              navigator.serviceWorker.register("./sw.js").then((reg) => {
                console.log("[M\xF4ngLink PWA] Service Worker registered:", reg.scope);
              }).catch((err) => {
                console.warn("[M\xF4ngLink PWA] Service Worker registration failed:", err);
              });
            });
          }
        }
      };
      function startApp() {
        if (!window.__monglinkApp) {
          window.__monglinkApp = new App();
        }
      }
      if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", startApp);
      } else {
        startApp();
      }
    }
  });
  require_main();
})();
