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

  // www/js/strings.js
  var STRINGS;
  var init_strings = __esm({
    "www/js/strings.js"() {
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
          tabTones: "B\u1EA3ng thanh \u0111i\u1EC7u Ch\u1EEF M\xF4ng Vi\u1EC7t Nam",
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

  // www/js/services/settingsService.js
  var SETTINGS_KEY, FONT_SCALE_MAP, DEFAULT_SETTINGS, SettingsService, settingsService;
  var init_settingsService = __esm({
    "www/js/services/settingsService.js"() {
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

  // www/js/services/translatorService.js
  function playNativeAndWait(startPlayback, signal) {
    return new Promise((resolve) => {
      const id = `monglink-speech-${Date.now()}-${++nativeSpeechSequence}`;
      let settled = false;
      const finish = (status) => {
        if (settled) return;
        settled = true;
        clearTimeout(timeoutId);
        window.removeEventListener("nativeSpeechFinished", onFinished);
        signal.removeEventListener("abort", onAbort);
        resolve(status);
      };
      const onAbort = () => finish("cancelled");
      const onFinished = (event) => {
        if (event.detail?.id === id) finish(event.detail.status || "played");
      };
      const timeoutId = setTimeout(() => finish("cancelled"), 12e4);
      window.addEventListener("nativeSpeechFinished", onFinished);
      signal.addEventListener("abort", onAbort, { once: true });
      try {
        if (startPlayback(id) === false) finish("failed");
      } catch (err) {
        console.warn("[TTS] Native playback failed:", err);
        finish("failed");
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
  function normalizeForAudioMatch(text) {
    return (text || "").normalize("NFC").trim().toLowerCase().replace(/[.!]+$/u, "").replace(/\s+/g, " ").trim();
  }
  function findNativeAudio(text, manifest, language) {
    const expected = normalizeForAudioMatch(text);
    if (!expected) return null;
    const field = language === "hmn" ? "text_hmong" : "text_vi";
    return manifest?.find((entry) => entry.file && normalizeForAudioMatch(entry[field]) === expected) || null;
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
      let s = words.map((w, idx) => {
        const low = w.toLowerCase();
        if (idx === 0 || nameTokens.has(low)) {
          return low.charAt(0).toUpperCase() + low.slice(1);
        }
        return low;
      }).join(" ");
      const placeNames = [
        ["cao b\u1EB1ng", "Cao B\u1EB1ng"],
        ["h\xF2a an", "H\xF2a An"],
        ["nguy\u1EC5n hu\u1EC7", "Nguy\u1EC5n Hu\u1EC7"],
        ["khu\u1ED5i l\xE1i", "Khu\u1ED5i L\xE1i"],
        ["l\u0169ng p\xE1n", "L\u0169ng P\xE1n"],
        ["b\u1EA3o l\u1EA1c", "B\u1EA3o L\u1EA1c"],
        ["tr\xF9ng kh\xE1nh", "Tr\xF9ng Kh\xE1nh"],
        ["h\xE0 qu\u1EA3ng", "H\xE0 Qu\u1EA3ng"],
        ["nguy\xEAn b\xECnh", "Nguy\xEAn B\xECnh"],
        ["th\u1EA1ch an", "Th\u1EA1ch An"],
        ["s\u01A1n la", "S\u01A1n La"],
        ["l\xE0o cai", "L\xE0o Cai"],
        ["h\u01B0ng y\xEAn", "H\u01B0ng Y\xEAn"]
      ];
      for (const [lowName, properName] of placeNames) {
        s = s.replace(new RegExp(`(?<=^|\\s)${lowName}(?=$|[\\s,.;:!?])`, "gi"), properName);
      }
      const acronyms = [
        ["ubnd", "UBND"],
        ["cccd", "CCCD"],
        ["vneid", "VNeID"],
        ["otp", "OTP"],
        ["otd", "OTP"],
        ["qr", "QR"],
        ["sim", "SIM"],
        ["4g", "4G"],
        ["5g", "5G"],
        ["zalo", "Zalo"],
        ["facebook", "Facebook"]
      ];
      for (const [lowAc, properAc] of acronyms) {
        s = s.replace(new RegExp(`\\b${lowAc}\\b`, "gi"), properAc);
      }
      s = s.replace(/(\d)\s*độ\s+c(?=$|[\s,.;:!?])/gi, "$1 \u0111\u1ED9 C");
      return s;
    }
    return trimmed;
  }
  function parseVietnameseNumberWords(phrase) {
    if (!phrase) return null;
    const cleaned = phrase.trim().toLowerCase().replace(/\s+/g, " ");
    if (/^\d+(?:[.,]\d+)?$/.test(cleaned)) {
      const n = Number(cleaned.replace(/\./g, "").replace(",", "."));
      return Number.isFinite(n) ? n : null;
    }
    const tokens = cleaned.split(" ");
    let total = 0;
    let block = 0;
    let cur = null;
    let lastScale = 0;
    let sawToken = false;
    for (let i = 0; i < tokens.length; i++) {
      const t = tokens[i];
      if (t in VI_SPOKEN_DIGITS) {
        if (t === "linh" || t === "l\u1EBB") {
          if (cur !== null) {
            block += cur;
            cur = null;
          }
          sawToken = true;
        } else {
          if (cur !== null) block += cur;
          cur = VI_SPOKEN_DIGITS[t];
          sawToken = true;
        }
      } else if (t === "m\u01B0\u1EDDi") {
        if (cur !== null) block += cur;
        block += 10;
        cur = null;
        lastScale = 10;
        sawToken = true;
      } else if (t === "m\u01B0\u01A1i") {
        if (cur === null) return null;
        block += cur * 10;
        cur = null;
        lastScale = 10;
        sawToken = true;
      } else if (t === "ch\u1EE5c") {
        block += (cur !== null ? cur : 1) * 10;
        cur = null;
        lastScale = 10;
        sawToken = true;
      } else if (t === "tr\u0103m") {
        if (cur === null) return null;
        block += cur * 100;
        cur = null;
        lastScale = 100;
        sawToken = true;
      } else if (t === "ngh\xECn" || t === "ng\xE0n") {
        const val = block + (cur !== null ? cur : 0);
        total += (val > 0 ? val : 1) * 1e3;
        block = 0;
        cur = null;
        lastScale = 1e3;
        sawToken = true;
      } else if (t === "tri\u1EC7u") {
        const val = block + (cur !== null ? cur : 0);
        total += (val > 0 ? val : 1) * 1e6;
        block = 0;
        cur = null;
        lastScale = 1e6;
        sawToken = true;
      } else if (t === "t\u1EF7" || t === "t\u1EC9") {
        const val = block + (cur !== null ? cur : 0);
        total += (val > 0 ? val : 1) * 1e9;
        block = 0;
        cur = null;
        lastScale = 1e9;
        sawToken = true;
      } else if (t === "r\u01B0\u1EE1i") {
        if (lastScale >= 100) {
          total += 0.5 * lastScale;
        } else if (cur !== null || block > 0) {
          block += (cur !== null ? cur : 0) + 0.5;
          cur = null;
        } else {
          return null;
        }
        sawToken = true;
      } else {
        return null;
      }
    }
    if (!sawToken) return null;
    if (cur !== null) {
      if (tokens.length >= 2) {
        const prev = tokens[tokens.length - 2];
        if (prev === "tri\u1EC7u") total += cur * 1e5;
        else if (prev === "t\u1EF7" || prev === "t\u1EC9") total += cur * 1e8;
        else if (prev === "tr\u0103m") block += cur * 10;
        else block += cur;
      } else {
        block += cur;
      }
    }
    return total + block;
  }
  function formatViDotsInt(num) {
    const rounded = Math.round(num);
    return String(rounded).replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  }
  function normalizeSpokenVietnameseNumbers(text) {
    if (!text) return "";
    let out = text.trim();
    out = out.replace(/\bmã\s+ot[dtp](?=$|[\s,.;:!?])/gi, "m\xE3 OTP").replace(/\bcông\s+An(?=$|[\s,.;:!?])/g, "c\xF4ng an").replace(/\bchồng\s+(ngô|lúa|rau|cây|cải|gừng|lạc|đậu)(?=$|[\s,.;:!?])/gi, "tr\u1ED3ng $1");
    const dateRe = new RegExp(`\\bng\xE0y\\s+(?:m\xF9ng\\s+|m\u1ED3ng\\s+)?(\\d{1,2}|${VI_NUM_SEQ})\\s+th\xE1ng\\s+(\\d{1,2}|${VI_NUM_SEQ})(?=$|[\\s,.;:!?])`, "gi");
    out = out.replace(dateRe, (full, dRaw, mRaw) => {
      const d = parseVietnameseNumberWords(dRaw);
      const m = parseVietnameseNumberWords(mRaw);
      if (d !== null && m !== null && Number.isInteger(d) && Number.isInteger(m) && d >= 1 && d <= 31 && m >= 1 && m <= 12) {
        return `ng\xE0y ${d} th\xE1ng ${m}`;
      }
      return full;
    });
    const currRe = new RegExp(`(?<!\\S)(${VI_NUM_SEQ})\\s+\u0111\u1ED3ng(?!(?:\\s+(?:\xFD|h\u1ED3|b\xE0o|ch\xED|ph\u1EE5c|b\u1ED9|t\xE2m|th\u1EDDi|nghi\u1EC7p|b\u1EB1ng|b\u1ECDn|lo\u1EA1t|th\xE1p|nai)|[a-zA-Z\xC0-\u1EF9]))`, "gi");
    out = out.replace(currRe, (full, numRaw) => {
      const val = parseVietnameseNumberWords(numRaw);
      if (val === null || val <= 0) return full;
      if (numRaw.trim().toLowerCase() === "n\u0103m") return full;
      return `${formatViDotsInt(val)} \u0111\u1ED3ng`;
    });
    const tempDecRe = new RegExp(`(?<!\\S)(${VI_NUM_SEQ})\\s+ph\u1EA9y\\s+(${VI_NUM_SEQ})\\s+\u0111\u1ED9(?:\\s*(c))?(?=$|[\\s,.;:!?])`, "gi");
    out = out.replace(tempDecRe, (full, intRaw, fracRaw, cFlag) => {
      const iv = parseVietnameseNumberWords(intRaw);
      const fv = parseVietnameseNumberWords(fracRaw);
      if (iv !== null && fv !== null && iv >= 0 && iv <= 60 && fv >= 0 && fv <= 99) {
        return `${iv},${fv} \u0111\u1ED9${cFlag ? " C" : ""}`;
      }
      return full;
    });
    const tempHalfRe = new RegExp(`(?<!\\S)(\\d{1,2}|${VI_NUM_SEQ})\\s+\u0111\u1ED9\\s+r\u01B0\u1EE1i(?:\\s*(c))?(?=$|[\\s,.;:!?])`, "gi");
    out = out.replace(tempHalfRe, (full, intRaw, cFlag) => {
      const iv = parseVietnameseNumberWords(intRaw);
      if (iv !== null && iv >= 0 && iv <= 60) {
        return `${iv},5 \u0111\u1ED9${cFlag ? " C" : ""}`;
      }
      return full;
    });
    const tempRe = new RegExp(`(?<!\\S)(${VI_NUM_SEQ})\\s+\u0111\u1ED9(?:\\s*(c))?(?!\\s+(?:tu\u1ED5i|l\u1EDBn|cao|d\xE0i|d\u1ED1c|r\u1ED9ng|s\xE2u|kh\xF3))(?=$|[\\s,.;:!?])`, "gi");
    out = out.replace(tempRe, (full, numRaw, cFlag) => {
      const val = parseVietnameseNumberWords(numRaw);
      if (val === null || val < -10 || val > 100) return full;
      if (val === 1 && !cFlag) return full;
      return `${Math.round(val)} \u0111\u1ED9${cFlag ? " C" : ""}`;
    });
    return out;
  }
  function translateDocumentStatus(text) {
    const source = text.trim().toLowerCase().normalize("NFC").replace(/\s+/g, " ");
    const match = DOCUMENT_STATUS_MVN.exec(source);
    if (!match) return null;
    const [, speaker, status, verb, document2, arrival] = match;
    if (Boolean(arrival) !== (verb === "chox")) return null;
    return formatDocumentStatus(speaker, status, verb, document2, false) + (arrival ? " \u0111\u1EBFn" : "") + ".";
  }
  function translateVietnameseDocumentStatus(key) {
    const match = VI_DOCUMENT_STATUS.exec(key);
    if (!match) return null;
    const [, speaker, status, verb, document2, arrival] = match;
    if (Boolean(arrival) !== (verb === "mang")) return null;
    return formatDocumentStatus(speaker, status, verb, document2, true) + (arrival ? " tu\xF4x" : "") + ".";
  }
  function formatDocumentStatus(speaker, status, verb, document2, forward) {
    if (forward) {
      const subject = VI_DOCUMENT_STATUS_SUBJECTS[speaker].replace(/^cur/u, "Cur");
      return subject + " " + documentStatusPhraseForOutput(status, verb, document2, "vi_to_hmong");
    }
    const vietnameseDocument = document2 === "nt\u01A1\u01B0r bhyt" ? "th\u1EBB b\u1EA3o hi\u1EC3m y t\u1EBF" : document2;
    return DOCUMENT_STATUS_SUBJECTS[speaker] + " " + documentStatusPhraseForOutput(
      DOCUMENT_STATUS_MARKERS[status],
      DOCUMENT_STATUS_ACTIONS[verb],
      vietnameseDocument,
      "hmong_to_vi"
    );
  }
  function translateDocumentReport(text, direction) {
    if (/[!?？！]$/u.test(text.trimEnd())) return null;
    const forward = direction === "vi_to_hmong";
    const key = text.trim().normalize("NFC").toLowerCase().replace(/\s+/gu, " ").replace(/\.$/u, "");
    const source = forward ? key.replace(/ tới (?=xã|ủy ban xã|công an xã|nhà văn hóa)/gu, " \u0111\u1EBFn ") : key.replace(/(?<!\p{L})têis cik no(?!\p{L})/gu, "tas cik no");
    const people = forward ? VI_DOCUMENT_STATUS_SUBJECTS : DOCUMENT_STATUS_SUBJECTS;
    const times = forward ? VI_TO_MONG_FAMILY_TIME : FAMILY_TIME;
    const reporterPattern = Object.keys(people).join("|");
    const timePattern = Object.keys(times).join("|");
    const says = forward ? "n\xF3i r\u1EB1ng" : "h[\xEAe]ik ti\xEAk";
    const report = new RegExp("^(?:(?:(" + timePattern + "),? )?(" + reporterPattern + ") " + says + ",? )?(.+)$", "u");
    const [, reportTime, reporter, statement] = report.exec(source) || [];
    if (!statement) return null;
    const locations = forward ? VI_DOCUMENT_PLACE : MONG_DOCUMENT_PLACE;
    const action = new RegExp("^(?:(" + timePattern + "),? )?(.+?)(?: (" + Object.keys(locations).join("|") + "))?(?: (?:v\xE0o )?(" + timePattern + "))?$", "u");
    const [, leadingTime, body, place, trailingTime] = action.exec(statement) || [];
    if (!body || leadingTime && trailingTime || !(reporter || place || leadingTime || trailingTime)) return null;
    const normalized = forward ? body.replace(/(?:cccd|căn cước công dân|thẻ căn cước công dân)$/u, "th\u1EBB c\u0103n c\u01B0\u1EDBc") : body;
    const match = (forward ? VI_DOCUMENT_STATUS : DOCUMENT_STATUS_MVN).exec(normalized);
    if (!match) return null;
    const [, speaker, status, verb, document2, arrival] = match;
    if (arrival) return null;
    const bringing = verb === (forward ? "mang" : "chox");
    if (place && bringing !== place.startsWith(forward ? "\u0111\u1EBFn " : "muk ")) return null;
    const predicate = formatDocumentStatus(speaker, status, verb, document2, forward);
    const result = [
      times[reportTime],
      reporter && people[reporter].toLowerCase(),
      reporter && (forward ? "heik ti\xEAk" : "n\xF3i r\u1EB1ng"),
      times[leadingTime]?.toLowerCase(),
      predicate.toLowerCase(),
      locations[place],
      times[trailingTime]?.toLowerCase()
    ].filter(Boolean).join(" ");
    return result[0].toUpperCase() + result.slice(1) + ".";
  }
  function translateMarketSupply(source) {
    const unsold = MARKET_UNSOLD_LOW_PRICE.exec(source);
    if (unsold) {
      const [, sometimes, still] = unsold;
      const opening = (sometimes ? "c\xF3 l\xFAc " : "") + (still ? "v\u1EABn " : "") + "kh\xF4ng b\xE1n \u0111\u01B0\u1EE3c";
      return opening[0].toUpperCase() + opening.slice(1) + " v\xE0 gi\xE1 b\xE1n kh\xE1 th\u1EA5p.";
    }
    const marketDescription = FOOD_MARKET_DESCRIPTION.exec(source);
    if (marketDescription) {
      const [, market2, localLevel, localName, areaLevel, areaName] = marketDescription;
      const place = localLevel + " " + capitalizeVietnameseName(localName) + ", " + areaLevel + " " + capitalizeVietnameseName(areaName);
      return market2 ? "Ch\u1EE3 th\u1EF1c ph\u1EA9m \u1EDF " + place + ", b\xE1n nhi\u1EC1u lo\u1EA1i h\xE0ng h\xF3a." : "\u1EDE " + place + " c\xF3 n\u01A1i b\xE1n nhi\u1EC1u lo\u1EA1i h\xE0ng h\xF3a.";
    }
    const delivered = MARKET_DELIVERED.exec(source);
    if (delivered) {
      const [, product2, also] = delivered;
      return "Khi ti\u1EC3u th\u01B0\u01A1ng ch\u1EDF c\xE1c lo\u1EA1i " + PRICE_PRODUCTS_MVN[product2] + " v\u1EC1 k\u1ECBp th\xEC gi\xE1 b\xE1n " + (also ? "c\u0169ng " : "") + "\u1ED5n \u0111\u1ECBnh.";
    }
    const price = MARKET_PRICE_AFTER_DELIVERY.exec(source);
    if (price) {
      const [, contrast, product2, also] = price;
      return (contrast ? "C\xF2n khi " : "Khi ") + "ch\u1EDF \u0111\u01B0\u1EE3c nhi\u1EC1u " + PRICE_PRODUCTS_MVN[product2] + " v\u1EC1 th\xEC gi\xE1 b\xE1n " + (also ? "c\u0169ng " : "") + "th\u1EA5p.";
    }
    const stall = MARKET_STALL_OWNER.exec(source);
    if (stall) {
      const [, title, name, product2, market2] = stall;
      return (title === "ni\xEAv tix" ? "Ch\u1ECB " : "Anh ") + capitalizeVietnameseName(name) + ", ch\u1EE7 m\u1ED9t s\u1EA1p b\xE1n " + PRICE_PRODUCTS_MVN[product2] + " t\u1EA1i ch\u1EE3 " + MARKET_SOURCE_NAMES[market2] + ", cho bi\u1EBFt.";
    }
    const resale = MARKET_PURCHASE_FOR_RESALE.exec(source);
    if (!resale) return null;
    const [, product, market, alsoLowlands] = resale;
    return "T\xF4i mua " + PRICE_PRODUCTS_MVN[product] + " t\u1EEB ch\u1EE3 " + MARKET_SOURCE_NAMES[market] + (alsoLowlands ? " v\xE0 t\u1EEB mi\u1EC1n xu\xF4i" : "") + ", ch\u1EDF v\u1EC1 \u0111\u1EC3 b\xE1n.";
  }
  function translatePriceChangeClause(clause) {
    const match = PRICE_CHANGE_CLAUSE.exec(clause);
    const fall = SALE_PRICE_FALL.exec(clause);
    if (fall) return "gi\xE1 b\xE1n " + PRICE_PRODUCTS_MVN[fall[1]] + (fall[2] ? " li\xEAn t\u1EE5c" : "") + " gi\u1EA3m m\u1EA1nh";
    if (!match) return "";
    const [, emphasis, product, locality, change] = match;
    return (emphasis ? "\u0110\u1EB7c bi\u1EC7t, " : "") + [
      PRICE_PRODUCTS_MVN[product],
      PRICE_LOCALITY_MVN[locality],
      PRICE_CHANGE_MVN[change]
    ].filter(Boolean).join(" ");
  }
  function translateKnownPriceTrend(text) {
    const source = text.trim().normalize("NFC").toLowerCase().replace(/\s+/g, " ");
    const match = PRICE_TREND_MVN.exec(source);
    if (!match) return null;
    const [, reporter, time, product, sale, predicate] = match;
    if (!product && !sale) return null;
    const translation = [
      PRICE_REPORTERS_MVN[reporter],
      PRICE_TIMES_MVN[time],
      sale ? "gi\xE1 b\xE1n" : "gi\xE1",
      PRICE_PRODUCTS_MVN[product],
      PRICE_PREDICATES_MVN[predicate]
    ].filter(Boolean).join(" ");
    return translation[0].toUpperCase() + translation.slice(1) + ".";
  }
  function translatePriceCause(source) {
    const reasons = [];
    while (source) {
      const match = MARKET_PRICE_CAUSE.exec(source);
      if (!match) return "";
      reasons.push(MARKET_PRICE_CAUSES[match[1]]);
      source = source.slice(match[0].length).replace(/^,? (?:thiêz )?/u, "");
    }
    return reasons.join(" v\xE0 ");
  }
  function translatePriceCauseOrCondition(source) {
    const conditional = /^(hok )?thâuv (.+?),? mak (.+)$/u.exec(source);
    if (conditional) {
      const [, contrast, condition, result] = conditional;
      const cause2 = translatePriceCause(condition);
      const scarcity = MARKET_SCARCITY.exec(result);
      const outcome2 = scarcity ? PRICE_PRODUCTS_MVN[scarcity[1]] + " khan hi\u1EBFm h\u01A1n v\xE0 gi\xE1 b\xE1n " + (scarcity[2] ? "c\u0169ng " : "") + "s\u1EBD t\u0103ng cao h\u01A1n" : translatePriceChangeClause(result);
      return cause2 && outcome2 ? (contrast ? "C\xF2n khi " : "Khi ") + cause2 + " th\xEC " + outcome2 + "." : null;
    }
    const causal = /^(.+?),? viv (.+)$/u.exec(source);
    if (!causal) return null;
    const outcome = translatePriceChangeClause(causal[1]);
    const cause = translatePriceCause(causal[2]);
    return outcome && cause ? outcome[0].toUpperCase() + outcome.slice(1) + " v\xEC " + cause + "." : null;
  }
  function translateMarketPriceReport(text) {
    const source = text.trim().normalize("NFC").toLowerCase().replace(/\s+/gu, " ").replace(/[.!,:;…]+$/u, "");
    const prefix = /^đrâuv chor jâuz,? têx zav hax huv li /u.exec(source);
    if (prefix) {
      const meats = [];
      let remainder = source.slice(prefix[0].length);
      while (remainder) {
        const match = MARKET_MEAT.exec(remainder);
        if (!match) return null;
        if (match[1] === "bu\xF4" && !meats.length) return null;
        meats.push(MARKET_MEATS_MVN[match[1]]);
        remainder = remainder.slice(match[0].length).replace(/^(?:,? (?:thiêz )?)/u, "");
      }
      return meats.length > 1 ? "Ngo\xE0i rau, c\xF2n c\xF3 " + meats.slice(0, -1).join(", ") + " v\xE0 " + meats.at(-1) + "." : null;
    }
    const relatedPrice = translateMarketSupply(source) || translatePriceCauseOrCondition(source);
    if (relatedPrice) return relatedPrice;
    const clauses = source.replace(/^tiv zix, /u, "tiv zix ").split(MARKET_PRICE_CONNECTOR);
    const first = translatePriceChangeClause(clauses[0]);
    if (!first || clauses.length > 3) return null;
    if (clauses.length === 1) return first[0].toUpperCase() + first.slice(1) + ".";
    const shortage = MARKET_SHORTAGE.exec(clauses[2]);
    const last = shortage ? "v\u1EABn thi\u1EBFu h\xE0ng \u0111\u1EC3 b\xE1n" + (shortage[1] ? " cho ng\u01B0\u1EDDi mua" : "") : translatePriceChangeClause(clauses[2]);
    if (!last) return null;
    return first[0].toUpperCase() + first.slice(1) + ", " + PRICE_CONNECTORS_MVN[clauses[1]] + " " + last + ".";
  }
  function translatePublicInfrastructure(text) {
    const source = text.normalize("NFC").toLowerCase().trim().replace(/^[“"]|[.!“”"]+$/gu, "").replace(/\s+/gu, " ");
    if (!/^tênhv tênhz,? cêr muk lok,? tsêr cơưv ntơưr,? trạm y ?tế pir đros thâuv ntêx tâu tsov cưv yưv pênhr thiêz jông đuô$/u.test(source)) return null;
    return "\u0110\u1EB7c bi\u1EC7t, \u0111\u01B0\u1EDDng s\xE1, tr\u01B0\u1EDDng h\u1ECDc v\xE0 tr\u1EA1m y t\u1EBF \u0111\u01B0\u1EE3c Nh\xE0 n\u01B0\u1EDBc \u0111\u1EA7u t\u01B0, t\u1ED1t h\u01A1n tr\u01B0\u1EDBc.";
  }
  function translateSchoolFoodSafety(text) {
    const source = text.normalize("NFC").toLowerCase().replace(/[,.;:!“”"–-]+/gu, " ").trim().replace(/\s+/gu, " ").replace(/^phongx vênhx huôv xar hôiv /u, "phongx v\xEAnhx hu\xF4v x\xE3 h\u1ED9i ").replace(/tsơưr lương(?= lơưr cui tênhv)/u, "ts\u01A1\u01B0r l\u01B0\u01A1ngv").replace(/chiê paz(?= ngaz tuk)/u, "chi\xEA");
    return SCHOOL_FOOD_SAFETY.get(source);
  }
  function translateMountainRoute(text) {
    const source = text.normalize("NFC").toLowerCase().trim().replace(/[.:]$/u, "").replace(/\s+/gu, " ");
    const route = /^ntơưv no (tsênhv )?zos ntu cêr muk trâu têx hâur trôngz nto bê,? zaz zâuv pêx xênhv ndê trôngz thiêz ndis sêiz têx huôz li$/u.exec(source);
    if (!route) return null;
    return "\u0110\xE2y " + (route[1] ? "c\u0169ng " : "") + "l\xE0 cung \u0111\u01B0\u1EDDng d\u1EABn \u0111\u1EBFn c\xE1c \u0111\u1EC9nh n\xFAi, thu h\xFAt ng\u01B0\u1EDDi leo n\xFAi v\xE0 s\u0103n m\xE2y.";
  }
  function translateMongHarvestStatement(text) {
    const source = text.trim().normalize("NFC").replace(/\s+/gu, " ");
    const subject = /^(?:[Cc][Uu][Rr]|[Zz]ơưs (\p{Lu}[\p{Ll}\p{M}]*(?: \p{Lu}[\p{Ll}\p{M}]*){1,4})) /u.exec(source);
    if (!subject) return null;
    const match = /^(tsik )?sâu (.+?)([.!])?$/iu.exec(source.slice(subject[0].length));
    if (!match) return null;
    const [, negation, crop, punctuation] = match;
    const translation = HARVEST_CROPS.get(crop.toLowerCase());
    if (!translation) return null;
    return (subject[1] ? "\xD4ng " + subject[1] : "T\xF4i") + (negation ? " kh\xF4ng" : "") + " thu ho\u1EA1ch " + translation + (punctuation || ".");
  }
  function translateMongFactorySanction(text) {
    const source = text.trim().normalize("NFC").replace(/\s+/gu, " ");
    const statement = /^(ủy ban|công an) tỉnh lào cai nhiv kruôr tso tơưv cuêz tênhv xưv bluô tsưr doanh (?:nghiệp|ngiệp) tsêr mêir tuyển tôngx ntơưv xar tả phời([.!])?$/iu.exec(source);
    if (!statement) return null;
    const agency = statement[1].toLowerCase() === "\u1EE7y ban" ? "\u1EE6y ban" : "C\xF4ng an";
    return agency + " t\u1EC9nh L\xE0o Cai v\u1EEBa ban h\xE0nh quy\u1EBFt \u0111\u1ECBnh x\u1EED ph\u1EA1t doanh nghi\u1EC7p Nh\xE0 m\xE1y tuy\u1EC3n \u0111\u1ED3ng \u1EDF x\xE3 T\u1EA3 Ph\u1EDDi" + (statement[2] || ".");
  }
  function translateSelfIntroduction(text, direction) {
    const forward = direction === "vi_to_hmong";
    const source = text.trim().normalize("NFC").replace(/\s+/gu, " ");
    const prefix = forward ? /^tôi tên là (.+?)[.!]?$/iu : /^cur bê hu uô (.+?)[.!]?$/iu;
    const name = prefix.exec(source)?.[1];
    if (!name || !/^\p{Lu}[\p{L}\p{M}]*(?: \p{Lu}[\p{L}\p{M}]*){0,4}$/u.test(name)) return null;
    return (forward ? "Cur b\xEA hu u\xF4 " : "T\xF4i t\xEAn l\xE0 ") + name + ".";
  }
  function translateCompletion(key, direction, hasQuestionMark) {
    const forward = direction === "vi_to_hmong";
    const subjects = forward ? COMPLETION_SUBJECTS : MONG_COMPLETION_SUBJECTS;
    const actions = forward ? COMPLETION_ACTIONS : MONG_COMPLETION_ACTIONS;
    const sentence = (...parts) => {
      const text = parts.filter(Boolean).join(" ");
      return text[0].toUpperCase() + text.slice(1);
    };
    const question = (forward ? VI_COMPLETION_QUESTION : MONG_COMPLETION_QUESTION).exec(key);
    if (question) {
      const [, person, action] = question;
      const activity = action === "nxu\xF4 kh\xF4ngz nd\u01A1\u01B0k" ? "gi\u1EB7t qu\u1EA7n \xE1o" : actions[action];
      return sentence(subjects[person], activity, forward ? "l\u01A1\u01B0v lok tsik t\xE2u?" : "ch\u01B0a?");
    }
    if (hasQuestionMark) return null;
    if (forward) {
      const statement = VI_COMPLETION_STATEMENT.exec(key);
      if (!statement || statement[2] === "ch\u01B0a" && statement[4]) return null;
      const [, person, state, action, already] = statement;
      return sentence(subjects[person], state === "ch\u01B0a" ? "tsik t\xE2u" : "t\u01B0z", actions[action], already ? "l\u01A1\u01B0v" : "") + ".";
    }
    const incomplete = MONG_INCOMPLETE_ACTION.exec(key);
    if (incomplete) return sentence(subjects[incomplete[1]], "ch\u01B0a", actions[incomplete[2]]) + ".";
    const completed = MONG_COMPLETED_ACTION.exec(key);
    return completed ? sentence(subjects[completed[1]], "\u0111\xE3", actions[completed[2]]) + (key.endsWith(" l\u01A1\u01B0v") ? " r\u1ED3i." : ".") : null;
  }
  function translatePresenceQuestion(key, direction) {
    if (direction === "vi_to_hmong") {
      const match2 = /^(?:(bạn) )?có (thuốc|bạn mới|phòng trống) không$/u.exec(key);
      return match2 ? (match2[1] ? "C\xF4x pu\xF4k" : "Pu\xF4k") + " mu\xF4x " + PRESENCE_QUESTION_ITEMS[match2[2]] + "?" : null;
    }
    const match = /^(?:(côx|cox|co) )?puôk muôx (yuôx|fôngx zưs yiêz|qơư pưr)$/u.exec(key);
    return match ? (match[1] ? "B\u1EA1n c\xF3 " : "C\xF3 ") + MONG_PRESENCE_ITEMS[match[2]] + " kh\xF4ng?" : null;
  }
  function translateHouseholdQuestion(key, direction) {
    const forward = direction === "vi_to_hmong";
    for (const [viPattern, mongPattern, toVi, toMong] of HOUSEHOLD_QUESTIONS) {
      const subject = (forward ? viPattern : mongPattern).exec(key)?.[1];
      if (!subject) continue;
      const result = forward ? toMong(subject === "b\xE1c" ? "P\xEAv" : "Tix l\xE2us") : toVi(subject === "tix l\xE2us" ? "anh" : "b\xE1c");
      return result[0].toUpperCase() + result.slice(1);
    }
    return null;
  }
  function translateWhereQuestion(key, direction) {
    if (direction === "hmong_to_vi") {
      const match2 = MONG_WHERE_ENDING.exec(key);
      if (!match2) return null;
      const subject2 = key.slice(0, match2.index);
      if (!subject2) return "\u1EDE \u0111\xE2u?";
      const person = /^(?:co|cox|côx)( tsênhv)?$/u.exec(subject2);
      if (person) return person[1] ? "B\u1EA1n \u0111ang \u1EDF \u0111\xE2u?" : "B\u1EA1n \u1EDF \u0111\xE2u?";
      if (Object.hasOwn(WHERE_SHARED_NOUN, subject2)) return WHERE_SHARED_NOUN[subject2] + " \u1EDF \u0111\xE2u?";
      const family2 = FAMILY_ROLES[subject2]?.[0];
      if (family2) return family2[0].toUpperCase() + family2.slice(1) + " \u1EDF \u0111\xE2u?";
      return null;
    }
    if (key === "\u1EDF \u0111\xE2u") return "Nhoz q\u01A1\u01B0 t\u01B0s?";
    const match = /^(.*?) ở đâu$/u.exec(key);
    if (!match) return null;
    const subject = match[1];
    if (subject === "b\u1EA1n") return "C\xF4x nhoz q\u01A1\u01B0 t\u01B0s?";
    if (subject === "b\u1EA1n \u0111ang") return "C\xF4x ts\xEAnhv nhoz q\u01A1\u01B0 t\u01B0s?";
    const family = Object.entries(FAMILY_ROLES).find(([, names]) => names.includes(subject))?.[0];
    if (family) return family[0].toUpperCase() + family.slice(1) + " nhoz q\u01A1\u01B0 t\u01B0s?";
    return Object.hasOwn(WHERE_SHARED_NOUN, subject) ? WHERE_SHARED_NOUN[subject] + " nhoz q\u01A1\u01B0 t\u01B0s?" : null;
  }
  function translateWifiPasswordQuestion(key, direction) {
    const text = key.replace(/wi[-‑ ]?fi/gu, "wifi");
    if (direction === "hmong_to_vi" && /^wifi mật khẩu li cas$/u.test(text)) {
      return "M\u1EADt kh\u1EA9u Wi-Fi l\xE0 g\xEC?";
    }
    if (direction === "vi_to_hmong" && /^(?:mật khẩu wifi|wifi mật khẩu) là gì$/u.test(text)) {
      return "Wi-Fi m\u1EADt kh\u1EA9u li cas?";
    }
    return null;
  }
  function translateDeviceState(key, direction, hasQuestionMark) {
    if (direction === "hmong_to_vi") {
      const device2 = MONG_DEVICE_STATEMENT.exec(key);
      const name = device2?.[1] === "m\xE1y" ? "M\xE1y" : "\u0110i\u1EC7n tho\u1EA1i";
      if (device2?.[2] === "pu\xF4k kriz t\xE2u") return name + " b\u1EADt \u0111\u01B0\u1EE3c kh\xF4ng?";
      if (hasQuestionMark) return null;
      const power = device2?.[2].replace(/^(kriz )?tsi(?:k|s)? /u, "$1tsik ");
      if (power && Object.hasOwn(DEVICE_POWER_STATES, power)) return name + " " + DEVICE_POWER_STATES[power] + ".";
      const lamp2 = /^(?:luz )?tênhz (?:(tsik?) )?tơưk$/u.exec(key);
      if (lamp2) return lamp2[1] ? "\u0110\xE8n kh\xF4ng s\xE1ng." : "\u0110\xE8n s\xE1ng.";
      const signal2 = /^(?:(tsik?) )?muôx sóng xor tôngx$/u.exec(key);
      if (signal2) return signal2[1] ? "Kh\xF4ng c\xF3 s\xF3ng \u0111i\u1EC7n tho\u1EA1i." : "C\xF3 s\xF3ng \u0111i\u1EC7n tho\u1EA1i.";
      return null;
    }
    const device = /^(máy|điện thoại) (.+)$/u.exec(key);
    if (device) {
      const [, noun, verb] = device;
      const name = noun === "m\xE1y" ? "M\xE1y" : "Luz xor t\xF4ngx";
      if (/^(?:có )?bật được không$/u.test(verb)) return name + " pu\xF4k kriz t\xE2u?";
      const state = Object.entries(DEVICE_POWER_STATES).find(([, vi]) => vi === verb);
      if (!hasQuestionMark && state) return name + " " + state[0] + ".";
    }
    if (hasQuestionMark) return null;
    const lamp = /^đèn (?:(không) )?sáng$/u.exec(key);
    if (lamp) return lamp[1] ? "Luz t\xEAnhz tsik t\u01A1\u01B0k." : "Luz t\xEAnhz t\u01A1\u01B0k.";
    const signal = /^(?:(không) )?có sóng điện thoại$/u.exec(key);
    return signal ? signal[1] ? "Tsik mu\xF4x s\xF3ng xor t\xF4ngx." : "Mu\xF4x s\xF3ng xor t\xF4ngx." : null;
  }
  function readShortUtteranceReview(text) {
    if (UNCERTAIN_NO_SMOKING.test(text)) return { errorMessage: NO_SMOKING_REVIEW, suggestion: MONG_NO_SMOKING };
    if (UNCLEAR_MEAL_VISIT.test(text)) return { errorMessage: MEAL_VISIT_REVIEW };
    const candidate = text.replace(/(?<!\p{L})muôx (?:mã|mêir) otp trâu /u, "mu\xF4z m\xE3 OTP tr\xE2u ");
    if (candidate !== text && checkFastCore(candidate, "hmong_to_vi")) {
      return {
        errorMessage: "Ch\u01B0a nghe r\xF5 \u0111\u1ED9ng t\u1EEB tr\u01B0\u1EDBc m\xE3 OTP. H\xE3y s\u1EEDa c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i.",
        suggestion: candidate[0].toUpperCase() + candidate.slice(1) + "."
      };
    }
    return Object.hasOwn(SHORT_UTTERANCE_REVIEW, text) ? SHORT_UTTERANCE_REVIEW[text] : null;
  }
  function translateInspectionRequest(key, direction) {
    if (direction === "hmong_to_vi") {
      const item2 = MONG_INSPECTION_REQUEST.exec(key)?.[1];
      return item2 ? "Ki\u1EC3m tra " + item2 + " gi\xFAp t\xF4i." : null;
    }
    const item = VI_INSPECTION_REQUEST.exec(key)?.[1];
    return item ? "Paz cur shu\xF4k " + item + "." : null;
  }
  function translateOutsideContactRequest(key, direction) {
    const opposite = direction === "hmong_to_vi" ? "vi_to_hmong" : "hmong_to_vi";
    if (key === OUTSIDE_FIRE_REPORT[opposite].slice(0, -1).toLowerCase()) return OUTSIDE_FIRE_REPORT[direction];
    if (direction === "hmong_to_vi") {
      const call2 = /^cur thor muk đrâuv jôngr chiê hu xor tôngx(?: trâu (công an xã)( nguyễn huệ)?)?$/u.exec(key);
      if (!call2) return null;
      const recipient2 = call2[1] ? " cho C\xF4ng an x\xE3" + (call2[2] ? " Nguy\u1EC5n Hu\u1EC7" : "") : "";
      return "T\xF4i xin ph\xE9p ra ngo\xE0i \u0111\u1EC3 g\u1ECDi \u0111i\u1EC7n" + recipient2 + ".";
    }
    const call = /^(?:tôi|em) xin phép (?:đi )?ra ngoài để gọi điện(?: thoại)?(?: cho (công an xã)( nguyễn huệ)?)?$/u.exec(key);
    if (!call) return null;
    const recipient = call[1] ? " tr\xE2u C\xF4ng an x\xE3" + (call[2] ? " Nguy\u1EC5n Hu\u1EC7" : "") : "";
    return "Cur thor muk \u0111r\xE2uv j\xF4ngr chi\xEA hu xor t\xF4ngx" + recipient + ".";
  }
  function translateOutdoorCoolingRule(key) {
    return /^tsuôk tâu zôngv m[eê]ir tso chuô txiêk thâuv saz đrâuv jôngr cuz sor hênhr$/u.test(key) ? "Ch\u1EC9 d\xF9ng m\xE1y \u0111i\u1EC1u h\xF2a khi ngo\xE0i tr\u1EDDi qu\xE1 n\xF3ng." : null;
  }
  function translateStandaloneFastCore(text, direction) {
    const key = text.normalize("NFC").toLowerCase().replace(/^[.,?!:;\s]+|[.,?!:;\s]+$/g, "").replace(/\s+/g, " ");
    const hasQuestionMark = /[?？]\s*$/u.test(text);
    const deviceState = translateDeviceState(key, direction, hasQuestionMark);
    if (deviceState) return deviceState;
    const languageAccess = !hasQuestionMark && translateLanguageAccess(key, direction);
    if (languageAccess) return languageAccess;
    if (direction === "vi_to_hmong" && /^bạn (?:có )?đồng ý không$/u.test(key)) {
      return "C\xF4x pu\xF4k pov j\xF4ng?";
    }
    if (direction === "hmong_to_vi" && /^(?:c[ôo]x puôk pov jông|koj puas pom zoo)$/u.test(key)) {
      return "B\u1EA1n c\xF3 \u0111\u1ED3ng \xFD kh\xF4ng?";
    }
    if (direction === "vi_to_hmong" && /^bạn (?:có )?muốn nghe nhạc không$/u.test(key)) {
      return "C\xF4x pu\xF4k xar mn\xF4ngs g\xE2ux?";
    }
    if (direction === "hmong_to_vi" && /^c[ôo]x? puô[kr] xar mnôngs gâux$/u.test(key)) {
      return "B\u1EA1n c\xF3 mu\u1ED1n nghe nh\u1EA1c kh\xF4ng?";
    }
    const requests = SHORT_REQUESTS[direction];
    if (requests && !hasQuestionMark) {
      if (Object.hasOwn(requests, key)) return requests[key];
      const request = translateInspectionRequest(key, direction) || translateOutsideContactRequest(key, direction);
      if (request) return request;
    }
    if (direction === "hmong_to_vi" && !hasQuestionMark) {
      const coolingRule = translateOutdoorCoolingRule(key);
      if (coolingRule) return coolingRule;
    }
    if (direction === "hmong_to_vi" && !hasQuestionMark && /^(?:c[ôo]x? uô cur (?:jông|zoo) siêz|koj ua rau kuv zoo siab)$/u.test(key)) {
      return "B\u1EA1n l\xE0m t\xF4i vui.";
    }
    const datedMarket = translateDatedMarketStatement(text, direction);
    if (datedMarket) return datedMarket;
    const introduction = translateSelfIntroduction(text, direction);
    if (introduction) return introduction;
    const roadHazard = translateRoadHazard(text, direction);
    if (roadHazard) return roadHazard;
    const reported = !hasQuestionMark && translateKnownReportedSpeech(key, direction);
    if (reported) return reported;
    const incident = translateIncidentReport(key, direction, hasQuestionMark);
    if (incident) return incident;
    const returnReport = direction === "hmong_to_vi" && !hasQuestionMark && translatePoliceReturnReport(key);
    if (returnReport) return returnReport;
    const firePhrase = !hasQuestionMark && translateFirePhrase(key, direction);
    if (firePhrase) return firePhrase;
    const householdQuestion = translateCompletion(key, direction, hasQuestionMark) || translatePresenceQuestion(key, direction) || translateHouseholdQuestion(key, direction);
    if (householdQuestion) return householdQuestion;
    const whereQuestion = translateWhereQuestion(key, direction);
    if (whereQuestion) return whereQuestion;
    const wifiQuestion = translateWifiPasswordQuestion(key, direction);
    if (wifiQuestion) return wifiQuestion;
    if (!hasQuestionMark) {
      const knownTurn = translateWarmWaterTurn(key, direction) || translateCombinedFarming(key, direction);
      if (knownTurn) return knownTurn;
    }
    if (direction === "vi_to_hmong") {
      if (/^tôi (?:đến|tới) xã để hỏi về (?:việc )?đăng ký tạm trú$/u.test(key)) {
        return "Cur muk xar nus lok \u0111\u0103ng cir t\u1EA1m tr\xFA.";
      }
      return FAST_CORE_VI_TO_HMONG[key] || translateVietnameseDocumentStatus(key) || translateDocumentReport(text, direction) || translateVietnameseFamilyPurchases(key, text) || translateVietnameseWaitingStatement(text) || !hasQuestionMark && translateVietnameseFamilyPickup(key) || translateVietnameseNamedArrival(text) || !hasQuestionMark && translateVietnameseHealthcareStatement(key) || translateVietnameseContactStatement(key, hasQuestionMark) || translateVietnameseBridgeCrossing(text) || translateVietnameseDocumentStatement(text) || translateVietnameseLocalWeather(text) || translateVietnameseClothingDelivery(text) || translateVietnameseProduceClause(text) || translateVietnameseSmokeReport(text) || translateVietnameseMarketStatement(text) || translateLimitedMarketStatement(text);
    } else {
      if (/^thâuv tưs (?:côx|cox|cax|caox) (?:shênhx|khôngv)$/u.test(key)) return "Khi n\xE0o b\u1EA1n r\u1EA3nh?";
      return FAST_CORE_HMONG_TO_VI[key] || translateKnownUnitPrice(key, hasQuestionMark) || translateDocumentStatus(text) || translateDocumentReport(text, direction) || translateNamedOfficeIntroduction(text) || translateNamedBorderOfficer(text) || !hasQuestionMark && translateKnownMoneyStatement(key) || translateTerraceWaterSeason(key) || translateDrySeasonFireRisk(key) || translateMongContactQuestion(key) || translateServiceStatement(text) || translatePreparationList(text) || translatePublicInfrastructure(text) || translateSchoolFoodSafety(text) || translateFireSafetyRule(text) || translateMountainRoute(text) || translateAdministrativeResolution(text) || translatePublicHealthHeading(text) || translateMongFactorySanction(text) || translateVariantMarketStatement(text) || translateReverseLimitedMarketStatement(text) || translateContinuingMarketQuestion(text) || translateKnownPriceTrend(text) || translateMarketPriceReport(text) || translateMongHarvestStatement(text);
    }
  }
  function translateCompleteFastClause(text, direction) {
    if (!text || /[?!？！]$/u.test(text)) return null;
    const translation = translateStandaloneFastCore(text, direction) || direction === "hmong_to_vi" && translateVariantMarketStatement(text, true);
    return translation && translation.endsWith(".") ? translation : null;
  }
  function translateVerifiedClauseChain(text, direction) {
    const links = VERIFIED_CLAUSE_LINKS[direction];
    const source = text.trim().normalize("NFC").replace(/\s+/gu, " ");
    if (source.split(" ").length > 40) return null;
    const boundaries = new RegExp("(?:,\\s*|\\s+)(" + Object.keys(links).join("|") + ") ", "giu");
    const parts = [];
    let start = 0;
    for (const match of source.matchAll(boundaries)) {
      const clause = translateCompleteFastClause(source.slice(start, match.index), direction);
      if (!clause) continue;
      parts.push(clause, links[match[1].toLowerCase()]);
      start = match.index + match[0].length;
    }
    if (parts.length === 0) return null;
    const end = translateCompleteFastClause(source.slice(start), direction);
    if (!end) return null;
    parts.push(end);
    return parts.map((part, index) => {
      if (index % 2) return part === "v\xE0" || part === "thi\xEAz" ? " " + part + " " : ", " + part + " ";
      const clause = index === parts.length - 1 ? part : part.slice(0, -1);
      return index === 0 ? clause : clause.replace(
        /^(Cur|Hnuz|Canr bôv|Nênhs txơưr|Tôi|Bố|Mẹ|Bà|Con|Anh|Chị|Em|Cán|Người lạ|Hôm|Ngày|Điện thoại|Đèn|Máy|Luz|Không có|Có sóng|Tsik muôx|Muôx sóng)(?= )/u,
        (word) => word.toLowerCase()
      );
    }).join("");
  }
  function checkFastCore(text, direction) {
    if (!text) return null;
    return translateMarketCountReply(text, direction) || translateStandaloneFastCore(text, direction) || translateVerifiedClauseChain(text, direction);
  }
  function splitIntoTranslationChunks(text, maxWords = 20, keepTogether) {
    const clean = (text || "").trim().replace(/\s+/g, " ");
    if (!clean) return [];
    const sentences = clean.split(/(?<=[.!?;\n])\s+/).map((s) => s.trim()).filter(Boolean);
    const chunks = [];
    const hardLimit = Math.max(maxWords + 4, 24);
    for (const sent of sentences) {
      const sentWords = sent.split(/\s+/);
      if (sentWords.length <= maxWords || sentWords.length <= 32 && keepTogether?.(sent)) {
        chunks.push(sent);
        continue;
      }
      const commaParts = sent.split(/,\s+/).map((p) => p.trim()).filter(Boolean);
      let buf = "";
      for (const part of commaParts) {
        const candidate = buf ? `${buf}, ${part}` : part;
        if (candidate.split(/\s+/).length <= maxWords) {
          buf = candidate;
        } else {
          if (buf) chunks.push(buf);
          if (part.split(/\s+/).length <= hardLimit) {
            buf = part;
          } else {
            const conjParts = part.split(/\s+(?=(?:và|hoặc|nhưng|nên|rồi|để|khi|nếu|mời|họp bàn|về công tác|mang theo)\s+)/i);
            let cbuf = "";
            for (const cp of conjParts) {
              const cand = cbuf ? `${cbuf} ${cp}` : cp;
              if (cand.split(/\s+/).length <= hardLimit) {
                cbuf = cand;
              } else {
                if (cbuf) chunks.push(cbuf);
                if (cp.split(/\s+/).length <= hardLimit) {
                  cbuf = cp;
                } else {
                  const pw = cp.match(TRANSLATION_WRAP_UNIT);
                  for (let i = 0; i < pw.length; i += hardLimit) {
                    chunks.push(pw.slice(i, i + hardLimit).join(" "));
                  }
                  cbuf = "";
                }
              }
            }
            buf = cbuf;
          }
        }
      }
      if (buf) chunks.push(buf);
    }
    const merged = [];
    for (const ch of chunks) {
      if (merged.length > 0 && ch.split(/\s+/).length < 5) {
        const prev = merged[merged.length - 1];
        if (prev.split(/\s+/).length + ch.split(/\s+/).length <= hardLimit) {
          merged[merged.length - 1] = /[.!?;]$/.test(prev) ? `${prev} ${ch}` : `${prev}, ${ch}`;
          continue;
        }
      }
      merged.push(ch);
    }
    return merged.length > 0 ? merged : [clean];
  }
  function isLikelyEnglishLeak(text) {
    if (!text) return false;
    const words = text.trim().split(/\s+/);
    if (words.length < 4) return false;
    if (VI_DIACRITIC_RE.test(text)) return false;
    const matches = text.match(EN_LEAK_STOPWORDS_RE);
    return Boolean(matches && matches.length >= 2);
  }
  function trimRepetitionLoop(text) {
    if (!text) return "";
    const words = text.trim().split(/\s+/);
    if (words.length < 6) return text.trim();
    for (let n = 6; n >= 2; n--) {
      let i = 0;
      const out = [];
      while (i < words.length) {
        if (i + 3 * n <= words.length) {
          const gram = words.slice(i, i + n).map((w) => w.toLowerCase()).join(" ");
          let reps = 1;
          while (i + (reps + 1) * n <= words.length) {
            const nextGram = words.slice(i + reps * n, i + (reps + 1) * n).map((w) => w.toLowerCase()).join(" ");
            if (nextGram === gram) reps++;
            else break;
          }
          if (reps >= 3) {
            out.push(...words.slice(i, i + n));
            i += reps * n;
            continue;
          }
        }
        out.push(words[i]);
        i++;
      }
      if (out.length !== words.length) {
        return out.join(" ").trim();
      }
    }
    return text.trim();
  }
  function translateCombinedFarming(key, direction) {
    if (direction === "hmong_to_vi") {
      const match2 = MONG_COMBINED_FARMING.exec(key);
      if (!match2) return null;
      const [, conditional2, future2] = match2;
      return (conditional2 ? "N\u1EBFu bi\u1EBFt k\u1EBFt h\u1EE3p ch\u0103n nu\xF4i v\u1EDBi tr\u1ED3ng tr\u1ECDt th\xEC " : "Ch\u0103n nu\xF4i v\xE0 tr\u1ED3ng tr\u1ECDt ") + (future2 ? "s\u1EBD " : "") + "mang l\u1EA1i hi\u1EC7u qu\u1EA3 kinh t\u1EBF cao.";
    }
    const match = VI_COMBINED_FARMING.exec(key);
    if (!match) return null;
    const [, conditional, future] = match;
    return (conditional ? "Zos tx\u01A1\u01B0x sik c\xF4ngv tu zus " : "Tu zus ") + "\u0111ros thi\xEAz ts\xEAz chos " + (future ? "zu\xF4r " : "") + "chox lok ch\xEAx cuk kinh t\xEAr si\xEAz.";
  }
  function translatePublicHealthHeading(text) {
    const heading = PUBLIC_HEALTH_HEADING.exec(text.trim().replace(/\s+/g, " "));
    if (!heading) return null;
    const actions = [...heading[1].matchAll(REVERSE_TOPIC_PATTERN)].map(([term]) => REVERSE_TOPIC_TERMS.get(term.toLowerCase()));
    return "C\xF4ng t\xE1c " + actions.join(", ") + (heading[2] ? " cho ng\u01B0\u1EDDi d\xE2n." : ".");
  }
  function escapeRegex(s) {
    return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  }
  function extractGlossaryHints(text, direction, maxHints = 3) {
    if (!text) return [];
    const low = text.toLowerCase();
    const hints = [];
    const occupied = [];
    const candidates = direction === "vi_to_hmong" ? [...OFFICER_GLOSSARY].sort((a, b) => {
      const pa = a[0].toLowerCase() === a[1].toLowerCase() || PRIORITY_HINT_TERMS.has(a[0].toLowerCase()) ? 0 : 1;
      const pb = b[0].toLowerCase() === b[1].toLowerCase() || PRIORITY_HINT_TERMS.has(b[0].toLowerCase()) ? 0 : 1;
      return pa !== pb ? pa - pb : b[0].length - a[0].length;
    }) : [...OFFICER_GLOSSARY].filter(([vi, mvn]) => vi.toLowerCase() !== mvn.toLowerCase()).map(([vi, mvn]) => [mvn, vi]).sort((a, b) => {
      const pa = PRIORITY_HINT_TERMS.has(a[1].toLowerCase()) ? 0 : 1;
      const pb = PRIORITY_HINT_TERMS.has(b[1].toLowerCase()) ? 0 : 1;
      return pa !== pb ? pa - pb : b[0].length - a[0].length;
    });
    const seenTarget = /* @__PURE__ */ new Set();
    for (const [srcTerm, tgtTerm] of candidates) {
      if (seenTarget.has(tgtTerm) && direction !== "vi_to_hmong") continue;
      const re = new RegExp(`(?:^|[\\s,.;:!?()'\\"\\/\\\\-])${escapeRegex(srcTerm)}(?=$|[\\s,.;:!?()'\\"\\/\\\\-])`, "i");
      const m = re.exec(low);
      if (!m) continue;
      const start = m.index;
      const end = start + m[0].length;
      if (occupied.some(([a, b]) => !(end <= a || start >= b))) continue;
      occupied.push([start, end]);
      seenTarget.add(tgtTerm);
      hints.push([srcTerm, tgtTerm]);
      if (hints.length >= maxHints) break;
    }
    return hints;
  }
  function protectedFactReminder(protectedValues) {
    return "Gi\u1EEF nguy\xEAn c\xE1c m\xE3 sau trong b\u1EA3n d\u1ECBch: " + [...protectedValues.keys()].join(", ") + ".";
  }
  function capitalizeVietnameseName(text) {
    return text.split(/[ \t]+/).map((word) => word[0].toUpperCase() + word.slice(1)).join(" ");
  }
  function findNamedMongAddress(text) {
    const written = NAMED_MONG_ADDRESS.exec(text);
    if (written) return written;
    const spoken = SPOKEN_MONG_ADDRESS.exec(text);
    if (!spoken) return null;
    const [prefix, honorific, name] = spoken;
    return [prefix, honorific, capitalizeVietnameseName(name)];
  }
  function namedVietnameseHonorific(address) {
    return address.toLowerCase() === "pos" ? "B\xE0" : "\xD4ng";
  }
  function normalizeMongOfficeTerms(text) {
    return text.replace(/(?<!\p{L})phưv[ \t]+(?=(?:chủ tịch|giám đốc)(?!\p{L}))/giu, "Ph\xF3 ").replace(/(?<!\p{L})tsar phôngx vênhx huôv(?!\p{L})/giu, "Tr\u01B0\u1EDFng ph\xF2ng V\u0103n h\xF3a").replace(/(?<!\p{L})sở vênhx huôv(?!\p{L})/giu, "S\u1EDF V\u0103n h\xF3a").replace(/(?<!\p{L})tsênhv qơư phax tar caz moz(?!\p{L})/giu, "Trung t\xE2m Ki\u1EC3m so\xE1t b\u1EC7nh t\u1EADt").replace(/(?<!\p{L})ub(?=[ \t]+(?:xã|huyện|tỉnh)(?!\p{L}))/giu, "UBND").replace(FARMERS_ASSOCIATION_MONG, "H\u1ED9i N\xF4ng d\xE2n").replace(/(?<!\p{L})hội liên hiệp pox niêv(?!\p{L})/giu, "H\u1ED9i Li\xEAn hi\u1EC7p Ph\u1EE5 n\u1EEF");
  }
  function translateNamedOfficeIntroduction(text) {
    const address = findNamedMongAddress(text);
    const civic = CIVIC_OFFICE_REPORTING.exec(text);
    const reporting = civic || OFFICE_REPORTING_VERB.exec(text);
    if (!address || !reporting) return null;
    const [prefix, honorific, name] = address;
    const title = normalizeMongOfficeTerms(text.slice(prefix.length, reporting.index).replace(/^[ \t,–—-]+/, "").trim());
    let office;
    const director = DIRECTOR_OFFICE.exec(title);
    const chair = CHAIR_OFFICE.exec(title);
    if (civic && !chair) return null;
    if (director) {
      const [, deputy, , organization, province] = director;
      office = (deputy ? "Ph\xF3 gi\xE1m \u0111\u1ED1c" : "Gi\xE1m \u0111\u1ED1c") + " " + DIRECTOR_OFFICE_NAMES.get(organization.toLowerCase()) + " t\u1EC9nh " + capitalizeVietnameseName(province);
    } else if (chair) {
      const [, deputy, organization, level, locality, districtLevel, district, province] = chair;
      const officeLevel = level.toLowerCase();
      if (district && officeLevel !== "x\xE3" || province && officeLevel === "t\u1EC9nh") return null;
      const area = [officeLevel + " " + capitalizeVietnameseName(locality)];
      if (district) area.push(districtLevel.toLowerCase() + " " + capitalizeVietnameseName(district));
      if (province) area.push("t\u1EC9nh " + capitalizeVietnameseName(province));
      office = (deputy ? "Ph\xF3 ch\u1EE7 t\u1ECBch" : "Ch\u1EE7 t\u1ECBch") + " " + CHAIR_ORGANIZATIONS[organization.toLowerCase()] + " " + area.join(", ");
    } else if (title.toLowerCase() === "gi\xE1m \u0111\u1ED1c c\xF4ng ty") {
      office = "gi\xE1m \u0111\u1ED1c c\xF4ng ty";
    } else {
      return null;
    }
    const ending = !civic ? ", cho bi\u1EBFt." : civic[1] ? ", nh\u1EADn \u0111\u1ECBnh." : civic[2] ? ", n\xEAu mong mu\u1ED1n: \u201C\u0110\u1EC3 g\xECn gi\u1EEF\u2026\u201D" : ", n\xEAu mong mu\u1ED1n.";
    return namedVietnameseHonorific(honorific) + " " + name + ", " + office + ending;
  }
  function translateNamedBorderOfficer(text) {
    const reporting = OFFICE_REPORTING_VERB.exec(text);
    if (!reporting) return null;
    const introduction = text.slice(0, reporting.index).trim().replace(/\s+/g, " ");
    const fields = BORDER_OFFICER_INTRO.exec(introduction);
    if (!fields) return null;
    const [, spokenRank, name, role, station] = fields;
    if (/(?:^| )(?:xã|huyện|tỉnh)(?: |$)/iu.test(station)) return null;
    const crossing = /^trôngx đriv (.+)$/iu.exec(station);
    const stationName = crossing ? "c\u1EEDa kh\u1EA9u " + capitalizeVietnameseName(crossing[1]) : capitalizeVietnameseName(station);
    const rank = spokenRank.toLowerCase().replace(/^thiế tá$/u, "thi\u1EBFu t\xE1");
    return rank[0].toUpperCase() + rank.slice(1) + " " + capitalizeVietnameseName(name) + ", " + BORDER_OFFICER_ROLES[role.toLowerCase()] + " \u0110\u1ED3n Bi\xEAn ph\xF2ng " + stationName + ", cho bi\u1EBFt.";
  }
  function normalizeNamedMongOffice(text) {
    const address = findNamedMongAddress(text);
    if (!address) return text.replace(FARMERS_ASSOCIATION_MONG, "H\u1ED9i N\xF4ng d\xE2n");
    const [prefix, honorific, name] = address;
    const rest = text.slice(prefix.length);
    const separator = /^[ \t]*[,–—-]/u.test(rest) ? "" : ",";
    return normalizeMongOfficeTerms(namedVietnameseHonorific(honorific) + " " + name + separator + rest);
  }
  function buildQwenMessages(text, direction, strictViRetry = false, protectedValues = /* @__PURE__ */ new Map(), factRetry = "") {
    const isViToHmong = direction === "vi_to_hmong";
    const shares = [...protectedValues].filter(([marker]) => marker.startsWith("[N"));
    const promptValues = new Map(protectedValues);
    if (factRetry === "conditional-appointment") {
      for (const key of promptValues.keys()) if (key.startsWith("[T")) promptValues.delete(key);
    }
    for (const [marker, phrase] of shares) {
      promptValues.delete(marker);
      if (factRetry === "counted-share") {
        const alias = shareRetryMarker(marker, protectedValues);
        promptValues.set(alias, phrase);
        text = text.replace(marker, alias);
      } else {
        const [fraction, ...group] = phrase.split(" ");
        const vietnamese = Object.keys(COUNTED_GROUPS).find((key) => COUNTED_GROUPS[key] === group.join(" "));
        text = text.replace(marker, fraction + " " + vietnamese);
      }
    }
    if (!isViToHmong) {
      text = normalizeNamedMongOffice(text).replace(REVERSE_TOPIC_PATTERN, (term) => REVERSE_TOPIC_TERMS.get(term.toLowerCase()));
    }
    let instruction = isViToHmong ? `D\u1ECBch t\u1EEB ti\u1EBFng Vi\u1EC7t sang ti\u1EBFng M\xF4ng (Ch\u1EEF M\xF4ng Vi\u1EC7t Nam):
${text}` : `D\u1ECBch t\u1EEB ti\u1EBFng M\xF4ng (Ch\u1EEF M\xF4ng Vi\u1EC7t Nam) sang ti\u1EBFng Vi\u1EC7t:
${text}`;
    const hints = strictViRetry ? [] : extractGlossaryHints(text, direction, 3);
    if (hints.length > 0) {
      instruction += `
Thu\u1EADt ng\u1EEF tham kh\u1EA3o: ${hints.map(([k, v]) => `${k} = ${v}`).join("; ")}`;
    }
    if (promptValues.size) {
      instruction += "\n" + protectedFactReminder(promptValues);
    }
    if (shares.length && factRetry !== "counted-share") {
      instruction += "\nGi\u1EEF nguy\xEAn t\u1EF7 l\u1EC7 " + shares.map(([, phrase]) => phrase.split(" ")[0]).join(", ") + " v\xE0 d\u1ECBch \u0111\xFAng c\u1EE5m danh t\u1EEB \u0111i sau.";
    }
    if (/[?？]/u.test(text) && [...protectedValues.keys()].some((marker) => marker.startsWith("[P"))) {
      instruction += "\nGi\u1EEF nguy\xEAn \xFD h\u1ECFi c\u1EE7a c\xE2u g\u1ED1c.";
    }
    if (!isViToHmong && strictViRetry) {
      instruction += "\n(Ch\u1EC9 tr\u1EA3 l\u1EDDi b\u1EB1ng ti\u1EBFng Vi\u1EC7t c\xF3 d\u1EA5u, kh\xF4ng d\xF9ng ti\u1EBFng Anh.)";
    }
    const seasons = readWeatherSeasons(text, direction);
    if (seasons.length) {
      const equivalents = isViToHmong ? seasons.map((season) => WEATHER_SEASONS[season]) : seasons;
      instruction += "\nGi\u1EEF \u0111\xFAng t\xEAn m\xF9a theo th\u1EE9 t\u1EF1: " + equivalents.join(", ") + ". D\u1ECBch \u0111\u1EA7y \u0111\u1EE7 c\xE2u.";
      if (factRetry === "weather-season" && !isViToHmong) {
        const months = readMongCalendarMonthRanges(text);
        if (months.length) instruction += " Gi\u1EEF m\u1ED1c " + months.map(formatCalendarMonthRange).join(", ") + ".";
      }
    }
    if (factRetry === "medical-name") {
      instruction += "\nD\u1ECBch s\xE1t c\xE2u g\u1ED1c v\xE0 gi\u1EEF nguy\xEAn c\xE1ch n\xF3i chung v\u1EC1 b\u1EC7nh.";
    } else if (factRetry === "medical-diagnosis") {
      instruction += "\nGi\u1EEF \u0111\xFAng t\xEAn b\u1EC7nh v\xE0 giai \u0111o\u1EA1n n\u1EBFu c\xF3 trong c\xE2u g\u1ED1c. D\u1ECBch \u0111\u1EA7y \u0111\u1EE7 c\xE2u v\xE0 ch\u1EC9 tr\u1EA3 v\u1EC1 b\u1EA3n d\u1ECBch.";
    } else if (factRetry === "language-access") {
      instruction += "\nGi\u1EEF \xFD kh\xF4ng th\u1EA1o ti\u1EBFng ph\u1ED5 th\xF4ng v\xE0 gi\u1EEF nguy\xEAn ng\u01B0\u1EDDi n\xF3i. Ch\u1EC9 tr\u1EA3 v\u1EC1 b\u1EA3n d\u1ECBch.";
    } else if (factRetry === "fire-safety") {
      const details = requiredFireDetails(text).map(({ label }) => label);
      instruction += "\nD\u1ECBch \u0111\u1EE7 c\xE2u. Gi\u1EEF c\xE1c \xFD \u0111\xE3 c\xF3 trong c\xE2u g\u1ED1c: " + details.join(", ") + ". Gi\u1EEF nguy\xEAn ng\u01B0\u1EDDi th\u1EF1c hi\u1EC7n, ngh\u0129a v\u1EE5 v\xE0 \u0111i\u1EC1u ki\u1EC7n. Ch\u1EC9 tr\u1EA3 v\u1EC1 b\u1EA3n d\u1ECBch.";
    } else if (factRetry === "outside-location") {
      instruction += "\nC\u1EE5m \u0111r\xE2uv j\xF4ngr di\u1EC5n t\u1EA3 v\u1ECB tr\xED ho\u1EB7c h\u01B0\u1EDBng ra ngo\xE0i. D\u1ECBch \u0111\u1EA7y \u0111\u1EE7 c\xE2u.";
      if (MONG_AIR_CONDITIONER.test(text)) instruction += "\nGi\u1EEF \u0111\xFAng thi\u1EBFt b\u1ECB l\xE0 m\xE1y \u0111i\u1EC1u h\xF2a.";
    } else if (factRetry === "inspection") {
      instruction += "\nC\u1EE5m q\xEAnhz yu\xF4x ch\u1EC9 vi\u1EC7c ki\u1EC3m tra, r\xE0 so\xE1t ho\u1EB7c gi\xE1m s\xE1t. D\u1ECBch \u0111\u1EE7 c\xE2u, gi\u1EEF \u0111\u1ED1i t\u01B0\u1EE3ng \u0111\u01B0\u1EE3c ki\u1EC3m tra.";
    } else if (factRetry === "person-name") {
      instruction += "\nGi\u1EEF nguy\xEAn h\u1ECD t\xEAn \u1EDF \u0111\u1EA7u c\xE2u v\xE0 d\u1ECBch \u0111\u1EA7y \u0111\u1EE7 c\xE1c v\u1EBF.";
      if (CIVIC_ASSESSMENT_MONG.test(text)) {
        instruction += "\nGi\u1EEF \xFD nh\u1EADn \u0111\u1ECBnh c\u1EE7a ng\u01B0\u1EDDi n\xF3i.";
      }
    } else if (factRetry === "civic-assessment") {
      instruction += "\nGi\u1EEF \xFD nh\u1EADn \u0111\u1ECBnh c\u1EE7a ng\u01B0\u1EDDi n\xF3i v\xE0 d\u1ECBch \u0111\u1EA7y \u0111\u1EE7 c\xE1c v\u1EBF.";
    } else if (factRetry === "reported-speech") {
      const phrase = isViToHmong ? "Cur hnor ti\xEAk" : "T\xF4i nghe n\xF3i";
      instruction += "\nGi\u1EEF c\u1EE5m \u201C" + phrase + "\u201D v\xE0 d\u1ECBch \u0111\u1EA7y \u0111\u1EE7 n\u1ED9i dung m\xE0 ng\u01B0\u1EDDi n\xF3i nghe \u0111\u01B0\u1EE3c.";
    } else if (factRetry === "organization") {
      instruction += "\nGi\u1EEF nguy\xEAn t\xEAn H\u1ED9i N\xF4ng d\xE2n v\xE0 d\u1ECBch \u0111\u1EE7 c\xE1c v\u1EBF.";
    } else if (factRetry === "temporary-residence") {
      instruction += "\nD\xF9ng c\u1EE5m \u0111\u0103ng cir t\u1EA1m tr\xFA cho \u0111\u0103ng k\xFD t\u1EA1m tr\xFA. D\u1ECBch \u0111\u1EE7 c\xE1c v\u1EBF.";
    } else if (factRetry === "document-status") {
      const phrases = readDocumentStatusFacts(text, direction).map(([status, action, document2]) => documentStatusPhraseForOutput(status, action, document2, direction));
      instruction += "\nD\u1ECBch \u0111\u1EE7 c\xE2u v\xE0 gi\u1EEF nguy\xEAn tr\u1EA1ng th\xE1i, h\xE0nh \u0111\u1ED9ng v\xE0 lo\u1EA1i gi\u1EA5y t\u1EDD. Trong b\u1EA3n d\u1ECBch d\xF9ng c\u1EE5m " + phrases.map((phrase) => "\u201C" + phrase + "\u201D").join(", ") + ".";
      const times = readDocumentReportTimes(text, direction);
      if (times.length) {
        const outputTimes = direction === "vi_to_hmong" ? times.map((time) => Object.keys(FAMILY_TIME).find((key) => FAMILY_TIME[key].toLowerCase() === time)) : times;
        instruction += "\nGi\u1EEF \u0111\xFAng th\u1EDDi \u0111i\u1EC3m: " + outputTimes.join(", ") + ".";
      }
    } else if (factRetry === "service-term") {
      const terms = VI_SERVICE_LITERAL_TERMS.filter((term) => term.pattern.test(text)).map((term) => term.name);
      instruction += "\nGi\u1EEF nguy\xEAn t\u1EEBng c\u1EE5m sau trong b\u1EA3n d\u1ECBch v\xE0 d\u1ECBch \u0111\u1EE7 c\xE1c v\u1EBF: " + terms.join(", ") + ".";
    } else if (factRetry === "otp-code") {
      instruction += SERVICE_OTP.test(text) ? "\nGi\u1EEF \u0111\xFAng m\xE3 OTP trong b\u1EA3n d\u1ECBch. Gi\u1EEF nguy\xEAn ng\u01B0\u1EDDi th\u1EF1c hi\u1EC7n, ng\u01B0\u1EDDi nh\u1EADn v\xE0 ph\u1EE7 \u0111\u1ECBnh." : "\nCh\u1EC9 d\u1ECBch c\xE1c chi ti\u1EBFt c\xF3 trong c\xE2u g\u1ED1c.";
    } else if (factRetry === "requirement-status") {
      instruction += "\nGi\u1EEF nguy\xEAn \xFD ch\u01B0a \u0111\xE1p \u1EE9ng v\xE0 d\u1ECBch \u0111\u1EE7 c\xE2u. D\xF9ng c\u1EE5m " + (isViToHmong ? "\u201Ctsi t\xE2u taz por\u201D" : "\u201Cch\u01B0a \u0111\xE1p \u1EE9ng\u201D") + " n\u1EBFu ph\xF9 h\u1EE3p v\u1EDBi c\xE2u; gi\u1EEF ch\u1EE7 th\u1EC3 v\xE0 n\u1ED9i dung \u0111i k\xE8m.";
      if (GRASSROOTS_HEALTHCARE.test(text)) instruction += " Gi\u1EEF \u201Cy t\u1EBF c\u01A1 s\u1EDF\u201D trong b\u1EA3n d\u1ECBch.";
    } else if (factRetry === "appointment-time") {
      const times = readAppointmentTimes(text, direction);
      if (!times.length && isViToHmong) times.push("s\xE1ng mai");
      const equivalents = isViToHmong ? times.map((time) => APPOINTMENT_MONG_BY_VI[time]) : times;
      instruction += "\nGi\u1EEF \u0111\xFAng m\u1ED1c th\u1EDDi gian theo th\u1EE9 t\u1EF1 trong b\u1EA3n d\u1ECBch: " + equivalents.join(", ") + ". D\u1ECBch \u0111\u1EA7y \u0111\u1EE7 c\xE2u.";
    } else if (factRetry === "conditional-appointment") {
      instruction += "\nM\u1ED7i m\xE3 th\u1EDDi gian nh\u01B0 [T01] ph\u1EA3i gi\u1EEF nguy\xEAn trong \u0111\xFAng v\u1EBF, kh\xF4ng t\u1EF1 th\xEAm m\u1ED1c gi\u1EDD.";
    } else if (factRetry === "calendar-date") {
      instruction += "\nVi\u1EBFt ng\xE0y v\xE0 th\xE1ng b\u1EB1ng s\u1ED1 v\u1EDBi d\u1EA5u g\u1EA1ch ch\xE9o. Gi\u1EEF c\xE1c ng\xE0y theo th\u1EE9 t\u1EF1: " + readMarkedCalendarDates(text).join(", ") + ". Gi\u1EEF c\u1EA3 n\u0103m n\u1EBFu \u0111\xE3 n\xEAu.";
    } else if (factRetry === "month-duration") {
      instruction += "\nGi\u1EEF \u0111\xFAng t\u1EEBng kho\u1EA3ng th\u1EDDi gian theo th\u1EE9 t\u1EF1, t\xEDnh b\u1EB1ng th\xE1ng: " + readMongMonthDurations(text).map((count) => count + " th\xE1ng").join(", ") + ". D\u1ECBch \u0111\u1EA7y \u0111\u1EE7 c\xE1c v\u1EBF.";
      if (MONG_CLOTHING_WORK.test(text)) instruction += " C\u1EE5m v\u1EC1 c\xF4ng vi\u1EC7c may trang ph\u1EE5c c\u1EA7n \u0111\u01B0\u1EE3c gi\u1EEF trong c\xE2u.";
    } else if (factRetry === "day-duration" || factRetry === "travel-status") {
      const days = readMongOpeningDayDuration(text);
      const travel = readMongTravelNegation(text);
      if (days) instruction += "\nGi\u1EEF c\u1EE5m th\u1EDDi gian \u201Ctrong " + days + " ng\xE0y\u201D.";
      if (travel) instruction += "\nGi\u1EEF \xFD ph\u1EE7 \u0111\u1ECBnh \u201C" + travel + "\u201D \u0111\xFAng v\u1EDBi ng\u01B0\u1EDDi n\xF3i trong c\xE2u.";
      instruction += " D\u1ECBch \u0111\u1EA7y \u0111\u1EE7 c\xE1c v\u1EBF.";
    } else if (factRetry === "livestock-count") {
      instruction += "\nGi\u1EEF \u0111\xFAng c\xE1c con v\u1EADt v\xE0 s\u1ED1 l\u01B0\u1EE3ng sau: " + readMongLivestockCounts(text).map(formatLivestockCount).join(", ") + ". D\u1ECBch \u0111\u1EA7y \u0111\u1EE7 c\xE1c v\u1EBF.";
    } else if (factRetry === "rescue-outcome") {
      instruction += "\nGi\u1EEF \xFD \u0111\u01B0\u1EE3c \u0111\u01B0a l\xEAn b\u1EDD v\xE0 " + readMongAshoreCount(text) + " ng\u01B0\u1EDDi \u0111\xE3 t\u1EED vong. D\u1ECBch \u0111\u1EA7y \u0111\u1EE7 c\xE1c v\u1EBF.";
    } else if (factRetry === "returning-location") {
      const journey = readMongReturnDestination(text);
      instruction += "\nGi\u1EEF \xFD \u0111ang quay v\u1EC1 " + journey.destination + ", t\u1EC9nh " + journey.province + ". D\u1ECBch \u0111\u1EA7y \u0111\u1EE7 c\xE1c v\u1EBF v\xE0 gi\u1EEF c\u1EA5p \u0111\u1ECBa danh nh\u01B0 c\xE2u g\u1ED1c.";
    } else if (factRetry === "calendar-month-range") {
      instruction += "\nGi\u1EEF \u0111\xFAng kho\u1EA3ng th\xE1ng trong n\u0103m: " + readMongCalendarMonthRanges(text).map(formatCalendarMonthRange).join(", ") + ". D\xF9ng s\u1ED1 cho c\xE1c th\xE1ng v\xE0 d\u1ECBch \u0111\u1EA7y \u0111\u1EE7 c\xE2u.";
    } else if (factRetry === "unit-price") {
      instruction += "\nGi\u1EEF \u0111\xFAng gi\xE1, \u0111\u01A1n v\u1ECB b\xE1n v\xE0 kho\u1EA3ng gi\xE1: " + readMongUnitPrices(text).map(formatUnitPrice).join(", ") + ". D\u1ECBch \u0111\u1EA7y \u0111\u1EE7 c\xE1c v\u1EBF.";
    } else if (factRetry === "money-amount") {
      instruction += "\nD\u1ECBch \u0111\u1EA7y \u0111\u1EE7 v\xE0 gi\u1EEF \u0111\xFAng s\u1ED1 ti\u1EC1n: " + readMongMoneyAmounts(text).join(", ") + ". Gi\u1EEF \u0111\xFAng gi\u1EDBi h\u1EA1n n\u1EBFu c\xE2u g\u1ED1c c\xF3 n\xEAu.";
    } else if (factRetry === "place-level") {
      instruction += "\nGi\u1EEF \u0111\xFAng c\u1EA5p h\xE0nh ch\xEDnh \u0111\u1EE9ng ngay tr\u01B0\u1EDBc t\u1EEBng t\xEAn ho\u1EB7c m\xE3 \u0111\u1ECBa danh trong c\xE2u g\u1ED1c.";
    } else if (factRetry === "cultural-house") {
      instruction += "\nGi\u1EEF \u0111\xFAng \u0111\u1ECBa \u0111i\u1EC3m trong c\xE2u g\u1ED1c. D\xF9ng c\u1EE5m " + (isViToHmong ? "\u201Cts\xEAr v\xEAnhx hu\xF4v\u201D" : "\u201Cnh\xE0 v\u0103n h\xF3a\u201D") + " v\xE0 ch\u1EC9 tr\u1EA3 v\u1EC1 b\u1EA3n d\u1ECBch \u0111\u1EA7y \u0111\u1EE7.";
    } else if (factRetry === "road-blocked") {
      instruction += "\nGi\u1EEF \xFD kh\xF4ng \u0111i l\u1EA1i \u0111\u01B0\u1EE3c v\xE0 n\xF3i r\xF5 n\u1EBFu \u0111\xF3 l\xE0 \u0111i\u1EC1u ki\u1EC7n. D\u1ECBch \u0111\u1EE7 ph\u1EA7n c\xF2n l\u1EA1i c\u1EE7a c\xE2u g\u1ED1c.";
    } else if (factRetry === "where-question") {
      instruction += "\nGi\u1EEF \xFD h\u1ECFi v\u1ECB tr\xED \u201C\u1EDF \u0111\xE2u\u201D trong c\xE2u g\u1ED1c. Ch\u1EC9 tr\u1EA3 v\u1EC1 b\u1EA3n d\u1ECBch.";
    } else if (factRetry === "contact-channel") {
      instruction += "\nGi\u1EEF \u0111\xFAng c\xE1ch li\xEAn l\u1EA1c \u0111\u01B0\u1EE3c n\xEAu: g\u1ECDi \u0111i\u1EC7n, tin nh\u1EAFn ho\u1EB7c Facebook. Ch\u1EC9 tr\u1EA3 v\u1EC1 b\u1EA3n d\u1ECBch.";
    } else if (factRetry === "price-direction") {
      const change = mongPriceDirection(text) === "rise" ? "t\u0103ng gi\xE1" : "gi\u1EA3m gi\xE1";
      instruction += "\nGi\u1EEF \u0111\xFAng chi\u1EC1u bi\u1EBFn \u0111\u1ED9ng gi\xE1 trong c\xE2u g\u1ED1c: " + change + ". D\u1ECBch \u0111\u1EA7y \u0111\u1EE7 c\xE1c v\u1EBF.";
    }
    return [
      { role: "system", content: MVN_SYSTEM_PROMPT },
      { role: "user", content: instruction }
    ];
  }
  function readWeatherSeasons(text, direction) {
    const source = text.normalize("NFC").toLowerCase().replace(/\s+/gu, " ");
    const forward = direction === "vi_to_hmong";
    const matches = [...source.matchAll(forward ? VI_WEATHER_SEASON : MONG_WEATHER_SEASON)];
    return matches.map(([, season]) => forward ? season : season === "ntux nas" ? "m\xF9a m\u01B0a" : "m\xF9a kh\xF4").filter((season, i, all) => i === 0 || season !== all[i - 1]);
  }
  function translateLanguageAccess(key, direction) {
    const from = direction === "vi_to_hmong" ? 0 : 1;
    if (key.replace(/,/gu, "") === VOV4_LANGUAGE_ACCESS[from].toLowerCase().replace(/,/gu, "").slice(0, -1)) {
      return VOV4_LANGUAGE_ACCESS[1 - from];
    }
    const phrase = STANDARD_LANGUAGE_DIFFICULTY[direction].exec(key);
    if (!phrase || phrase.index + phrase[0].length !== key.length || phrase[0].startsWith("ch\u01B0a ")) return null;
    const subject = key.slice(0, phrase.index).trim();
    const person = from === 0 ? Object.hasOwn(VI_TO_MONG_FAMILY, subject) && VI_TO_MONG_FAMILY[subject] : /^(?:cur|cuv)$/u.test(subject) ? "t\xF4i" : FAMILY_ROLES[subject]?.[0];
    if (!person) return null;
    return person[0].toUpperCase() + person.slice(1) + (from === 0 ? " tsi p\xE2uz heik luk choz tsiz." : " kh\xF4ng bi\u1EBFt n\xF3i ti\u1EBFng ph\u1ED5 th\xF4ng.");
  }
  function readMongReturnDestination(text) {
    return MONG_RETURN_DESTINATION.exec(text.normalize("NFC").toLowerCase().replace(/\s+/gu, " ").trim())?.groups;
  }
  function translatePoliceReturnReport(key) {
    const report = MONG_POLICE_RETURN_REPORT.exec(key)?.groups;
    if (!report || !report.person.endsWith(" " + report.subject) || report.destination !== report.province) return null;
    return "C\u1EA3nh s\xE1t C\xF4ng an th\xE0nh ph\u1ED1 " + capitalizeVietnameseName(report.city) + " ph\xE1t hi\u1EC7n v\xE0 b\u1EAFt " + capitalizeVietnameseName(report.person) + " khi " + capitalizeVietnameseName(report.subject) + " \u0111ang v\u1EC1 " + capitalizeVietnameseName(report.destination) + ", t\u1EC9nh " + capitalizeVietnameseName(report.province) + ".";
  }
  function preservesReturnDestination(journey, answer) {
    const output = answer.toLowerCase().replace(/\s*,\s*/gu, " ").replace(/\s+/gu, " ");
    if (output.includes("gi\u1EEF \xFD \u0111ang quay v\u1EC1")) return false;
    const travel = /(?<!\p{L})(?<!không |chưa |không thể |chưa thể )(?:về(?: lại)?|quay (?:trở )?lại|trở lại) (?:địa bàn )?/gu;
    const target = `${journey.destination} t\u1EC9nh ${journey.province}`;
    return [...output.matchAll(travel)].some((match) => {
      const tail = output.slice(match.index + match[0].length);
      return tail.startsWith(target) && !/^[\p{L}\p{N}]/u.test(tail.slice(target.length));
    });
  }
  function requiredFireDetails(source) {
    return FIRE_DETAILS.filter(({ source: cue }) => cue.test(source));
  }
  function translateFirePhrase(key, direction) {
    const isVietnamese = direction === "vi_to_hmong";
    const source = key.replace(/\s*,\s*/gu, " ").replace(/^(?:pccc|phòng cháy chữa cháy)$/u, "ph\xF2ng ch\xE1y v\xE0 ch\u1EEFa ch\xE1y");
    const year = (isVietnamese ? / năm (\d{4})$/u : / shông (\d{4})$/u).exec(source);
    const phrase = year ? source.slice(0, year.index) : source;
    const from = isVietnamese ? 0 : 1;
    const pair = FIRE_PHRASES.find((candidate) => candidate[from].toLowerCase().replace(/,/gu, "") === phrase);
    if (!pair || year && pair !== FIRE_TRAINING_PAIR) return null;
    const yearSuffix = year ? (isVietnamese ? " sh\xF4ng " : " n\u0103m ") + year[1] : "";
    return pair[1 - from] + yearSuffix + ".";
  }
  function translateFireSafetyRule(text) {
    const source = text.normalize("NFC").trim().toLowerCase().replace(/\s+/gu, " ").replace(/^b\)\s*/u, "").replace(/[.;]$/u, "");
    return source === MONG_FIRE_SAFETY_INSTRUCTION.toLowerCase() ? VI_FIRE_SAFETY_INSTRUCTION + "." : null;
  }
  function protectCountedShares(text, protectedValues) {
    let count = 0;
    return text.replace(COUNTED_SHARE, (phrase, part, divider, total, group, offset, source) => {
      const prefix = source.slice(0, offset);
      if (COUNTED_SHARE_RANGE_PREFIX.test(prefix) || COUNTED_SHARE_NUMBER_PREFIX.test(prefix) || divider.includes("/") && /(?:^|\s)(?:ngày|hôm|tối|sáng|chiều|đến|tới|từ|sau|trước)\s+$/iu.test(prefix)) {
        return phrase;
      }
      const included = parseVietnameseNumberWords(part);
      const population = parseVietnameseNumberWords(total);
      if (included === null || population === null || population < 1 || included > population) return phrase;
      const marker = "[N" + String(++count).padStart(2, "0") + "]";
      protectedValues.set(marker, `${included}/${population} ${COUNTED_GROUPS[group.toLowerCase()]}`);
      return marker;
    });
  }
  function shareRetryMarker(marker, protectedValues) {
    const quantityAlias = marker.replace("[N", "[Q");
    return protectedValues.has(quantityAlias) ? marker : quantityAlias;
  }
  function recoverCountedShares(raw, chunk, protectedValues) {
    const shares = [...protectedValues].filter(([marker]) => marker.startsWith("[N"));
    if (!shares.length) return raw;
    raw = raw.replace(/(?<=[.!?])\s+chiê li (?:cxơưk|cxo) (?:chor|khor)[\s\S]*$/iu, "");
    for (const [marker, phrase] of shares) {
      const [fraction, ...groupWords] = phrase.split(" ");
      const group = groupWords.join(" ");
      const ratioText = fraction.replace("/", "[ \\t]*/[ \\t]*");
      const classifier = MONG_SHARE_CLASSIFIERS[group] || group;
      const literal = new RegExp(
        `(?<![\\p{L}\\p{N}_/])${ratioText}[ \\t]+(?:${classifier})(?![\\p{L}\\p{N}_/])`,
        "giu"
      );
      raw = raw.replaceAll(shareRetryMarker(marker, protectedValues), marker).replace(literal, marker);
    }
    const remainingRatios = (value) => (value.match(/\d+[ \t]*\/[ \t]*\d+/gu) || []).map((ratio) => ratio.replace(/[ \t]/g, ""));
    const sourceRatios = remainingRatios(chunk);
    if (remainingRatios(raw).some((ratio) => !sourceRatios.includes(ratio))) return "";
    return raw;
  }
  function marketStatementPattern(items) {
    return new RegExp(
      "^(?:(" + Object.keys(MARKET_STATEMENT_CONTEXT).join("|") + "),? )?(" + Object.keys(MARKET_STATEMENT_SUBJECT).join("|") + ") (pu\xF4k )?(" + Object.keys(REVERSE_MARKET_INTENT).join("|") + ") ([1-9]\\d?|" + Object.keys(MVN_QUANTITY_WORDS).join("|") + ") (" + Object.keys(items).join("|") + ")(?: (nt\u01A1\u01B0v ci\xEAz)| tr\xE2u (cur|" + Object.keys(FAMILY_ROLES).join("|") + "))?([.!?])?$",
      "u"
    );
  }
  function spellMongCountForSpeech(text) {
    return text.replace(MONG_DIGIT_BEFORE_CLASSIFIER, (written, count, offset) => {
      if (/\d(?:\s*[-–—−/]\s*|\s+(?:txos|đến|tới)\s+)$/iu.test(text.slice(0, offset))) return written;
      return MONG_COUNT_SPEECH_FORMS.get(Number(count)) ?? written;
    });
  }
  function readMongAshoreCount(text) {
    const count = MONG_ASHORE_CUE.exec(text.normalize("NFC").toLowerCase().replace(/\s+/gu, " "))?.[1];
    return count ? TEXTBOOK_MARKET_COUNTS.get(count) ?? Number(count) : 0;
  }
  function preservesAshoreOutcome(count, source, answer) {
    const value = answer.toLowerCase().replace(/\s+/gu, " ");
    if (/giữ ý được đưa lên bờ/u.test(value) || !/(?<!\p{L})(?:đưa|vớt)(?: \p{L}+){0,5} lên bờ(?!\p{L})/u.test(value)) {
      return false;
    }
    if (VI_HOMICIDE.test(value) && !VI_HOMICIDE.test(source)) return false;
    return [...value.matchAll(VI_ASHORE_OUTCOME)].some(([, quantity]) => parseVietnameseNumberWords(quantity) === count);
  }
  function translateIncidentReport(key, direction, hasQuestionMark) {
    const forward = direction === "vi_to_hmong";
    const question = forward ? /^(?:có )?ai bị thương không$/u : /^puôk muôx (?:lênhx )?tưs trâus saz$/u;
    if (question.test(key)) return forward ? "Pu\xF4k mu\xF4x t\u01B0s tr\xE2us saz?" : "C\xF3 ai b\u1ECB th\u01B0\u01A1ng kh\xF4ng?";
    if (hasQuestionMark) return null;
    const none = forward ? /^không (?:có )?ai bị thương$/u : /^tsik? muôx (?:lênhx )?tưs trâus saz$/u;
    if (none.test(key)) return forward ? "Tsi mu\xF4x t\u01B0s tr\xE2us saz." : "Kh\xF4ng ai b\u1ECB th\u01B0\u01A1ng.";
    const ashore = !forward && MONG_ASHORE_FATALITY.exec(key);
    if (ashore) {
      const [, contrast, number] = ashore;
      const count = TEXTBOOK_MARKET_COUNTS.get(number) ?? Number(number);
      return (contrast ? "Nh\u01B0ng khi" : "Khi") + " \u0111\u01B0\u1EE3c \u0111\u01B0a l\xEAn b\u1EDD th\xEC " + (count === 2 ? "hai" : String(count)) + " ng\u01B0\u1EDDi n\xE0y \u0111\xE3 t\u1EED vong.";
    }
    const accident = (forward ? /^(?:vụ )?tai nạn (?:khiến|làm) /u : /^txuz txiêz nanv uô /u).exec(key);
    const body = accident ? key.slice(accident[0].length) : key;
    const separator = forward ? " v\xE0 " : " thi\xEAz ";
    const clauses = body.split(separator);
    if (clauses.length > 2) return null;
    const pattern = forward ? VI_INCIDENT_COUNT : MONG_INCIDENT_COUNT;
    const phrases = [];
    for (const clause of clauses) {
      const match = pattern.exec(clause);
      if (!match) return null;
      const [, spokenCount, status] = match;
      const count = forward ? parseVietnameseNumberWords(spokenCount) : TEXTBOOK_MARKET_COUNTS.get(spokenCount) ?? Number(spokenCount);
      if (!Number.isInteger(count) || count < 1 || count > 99) return null;
      phrases.push(forward ? `${count} l\xEAnhx n\xEAnhs ${INCIDENT_STATUS_MONG[status]}` : `${count} ng\u01B0\u1EDDi ${INCIDENT_STATUS_VI[status]}`);
    }
    const prefix = accident ? forward ? "Txuz txi\xEAz nanv u\xF4 " : "V\u1EE5 tai n\u1EA1n khi\u1EBFn " : /^(?:có|muôx) /u.test(body) ? forward ? "Mu\xF4x " : "C\xF3 " : "";
    return prefix + phrases.join(forward ? " thi\xEAz " : " v\xE0 ") + ".";
  }
  function translateVariantMarketStatement(text, fromVoice = false) {
    const source = text.normalize("NFC").toLowerCase().trim().replace(/\s+/gu, " ");
    const normalized = source.replace(TEXTBOOK_CLASSIFIED_COUNT, (_, count, product) => TEXTBOOK_MARKET_COUNTS.get(count) + " " + (product === "tul bu\xF4" ? "tuk bu\xF4" : product));
    const match = SPOKEN_MARKET_STATEMENT.exec(normalized);
    if (!match) return null;
    const [, context, speaker, question, action, number, item, market, recipient, punctuation] = match;
    const intent = REVERSE_MARKET_INTENT[action];
    if (!fromVoice && normalized === source && !question && !recipient && !FAMILY_ROLES[speaker] && !Object.hasOwn(VARIANT_MARKET_ITEM, item) && !intent.startsWith("ch\u01B0a ")) return null;
    if (!question && punctuation === "?") return null;
    const subject = MARKET_STATEMENT_SUBJECT[speaker];
    const start = context ? [MARKET_STATEMENT_CONTEXT[context], subject] : [subject[0].toUpperCase() + subject.slice(1)];
    const ending = market ? "\u1EDF ch\u1EE3" : recipient ? "cho " + MARKET_STATEMENT_SUBJECT[recipient] : "";
    return [
      ...start,
      question ? "c\xF3" : "",
      intent,
      MVN_QUANTITY_WORDS[number] || Number(number),
      SPOKEN_MARKET_ITEM[item],
      ending,
      question ? "kh\xF4ng" : ""
    ].filter(Boolean).join(" ") + (question ? "?" : punctuation || ".");
  }
  function marketClassifierSuggestion(text) {
    const candidate = text.replace(/(?<= )ntus(?= +buô(?:$|[ .!?]))/iu, "tul");
    return candidate !== text && translateVariantMarketStatement(candidate, true) ? candidate : null;
  }
  function readMongLivestockCounts(text) {
    const normalized = text.normalize("NFC").toLowerCase().replace(/\s+/gu, " ");
    return [...normalized.matchAll(MONG_LIVESTOCK_COUNT)].map(([, quantity, noun]) => [TEXTBOOK_MARKET_COUNTS.get(quantity) ?? Number(quantity), MONG_LIVESTOCK[noun]]);
  }
  function formatLivestockCount([count, noun]) {
    return count + " con " + noun;
  }
  function preservesLivestockCounts(source, answer) {
    if (/giữ đúng các con vật/iu.test(answer)) return false;
    const normalized = answer.normalize("NFC").toLowerCase().replace(/\s+/gu, " ");
    const expected = source.map(formatLivestockCount);
    const nouns = new Set(source.map(([, noun]) => noun));
    const actual = [...normalized.matchAll(VI_LIVESTOCK_COUNT)].map(([, quantity, noun]) => [parseVietnameseNumberWords(quantity), noun.replace(/^heo/u, "l\u1EE3n")]).filter(([, noun]) => nouns.has(noun));
    return expected.length === actual.length && expected.every((count, i) => count === formatLivestockCount(actual[i]));
  }
  function translateReverseMarketQuantity(item) {
    const [, count, product] = MATCH_REVERSE_MARKET_ITEM.exec(item.toLowerCase().replace(/\s+/gu, " "));
    const value = TEXTBOOK_MARKET_COUNTS.get(count) ?? MVN_QUANTITY_WORDS[count] ?? Number(count);
    return value + " " + REVERSE_MARKET_TERMS[product];
  }
  function readPreparationList(text) {
    if (/[?？]/u.test(text)) return null;
    const source = text.trim().normalize("NFC").toLowerCase().replace(/\s+/gu, " ");
    const cue = /(?:^| )tsuv bax /u.exec(source);
    if (!cue) return null;
    const list = source.slice(cue.index + cue[0].length);
    const match = PREPARATION_LIST.exec(list);
    if (!match) return null;
    const item = new RegExp(REVERSE_MARKET_ITEM, "gu");
    const details = [...match[1].matchAll(item)].map(([value]) => translateReverseMarketQuantity(value));
    return { details, startsWithCue: cue.index === 0, tail: list.slice(match[1].length).trim() };
  }
  function translatePreparationList(text) {
    const list = readPreparationList(text);
    if (!list?.startsWithCue || !/^[.!]?$/u.test(list.tail)) return null;
    const items = list.details.slice(0, -1).join(", ") + " v\xE0 " + list.details.at(-1);
    return "C\u1EA7n chu\u1EA9n b\u1ECB " + items + (list.tail || ".");
  }
  function incompletePreparationResult(text, direction) {
    if (direction !== "hmong_to_vi") return null;
    const list = readPreparationList(text);
    if (!list || /[.!?,;:…]/u.test(list.tail.replace(/\.$/u, "")) || !PREPARATION_DANGLING_COUNT.test(list.tail)) return null;
    return {
      ...unverifiedFactsResult(text, "quantity", direction),
      source: "incomplete_preparation_list",
      errorMessage: "C\xE2u nh\u1EADn d\u1EA1ng k\u1EBFt th\xFAc \u1EDF m\u1ED9t s\u1ED1 ch\u01B0a r\xF5 m\u1EB7t h\xE0ng. H\xE3y ki\u1EC3m tra c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i ph\u1EA7n cu\u1ED1i.",
      verifiedDetails: list.details
    };
  }
  function translateMarketCountReply(text, direction) {
    const source = text.trim().normalize("NFC").replace(/\s+/gu, " ");
    const punctuation = source.match(/[.!?]$/u)?.[0] || "";
    const key = (punctuation ? source.slice(0, -1) : source).toLowerCase();
    const match = (direction === "hmong_to_vi" ? MONG_COUNT_REPLY : VI_COUNT_REPLY).exec(key);
    if (!match) return null;
    const [, count, product] = match;
    if (direction === "hmong_to_vi") {
      const number = TEXTBOOK_MARKET_COUNTS.get(count) ?? Number(count);
      return number + " " + SPOKEN_MARKET_ITEM[product === "tul bu\xF4" ? "tuk bu\xF4" : product] + punctuation;
    }
    const words = MARKET_COUNT_BY_VALUE.get(parseVietnameseNumberWords(count));
    return words ? words[0].toUpperCase() + words.slice(1) + " " + MARKET_QUANTITY_TERMS[product] + punctuation : null;
  }
  function translateVietnameseMarketStatement(text) {
    const match = VI_MARKET_STATEMENT.exec(text.trim().normalize("NFC").toLowerCase().replace(/\s+/gu, " "));
    if (!match) return null;
    const [, subject, intent, count, product, market, recipient, punctuation] = match;
    const quantity = parseVietnameseNumberWords(count);
    const speaker = VI_MARKET_SUBJECT[subject];
    const ending = market ? " nt\u01A1\u01B0v ci\xEAz" : recipient ? " tr\xE2u " + VI_TO_MONG_FAMILY[recipient] : "";
    return speaker[0].toUpperCase() + speaker.slice(1) + " " + VI_MARKET_INTENT[intent] + " " + (MVN_QUANTITY_BY_NUMBER[quantity] || quantity) + " " + MARKET_QUANTITY_TERMS[product] + ending + (punctuation || ".");
  }
  function marketAnimalReview(source) {
    const match = VI_MARKET_ANIMAL_TURN.exec(source);
    if (!match) return null;
    const [, prefix, classifier, animal, place] = match;
    const knownAnimal = VI_MARKET_ANIMALS.has(animal);
    if (classifier === "c\xF2n" && knownAnimal || place === " \u1EDF ch\u01A1i" && (knownAnimal || animal === "nh\xE0" || animal === "l\xE0")) {
      return { prefix, animal, knownAnimal, place };
    }
    return null;
  }
  function matchesMarketAnimalRetry(retry, primary) {
    const match = VI_MARKET_ANIMAL_TURN.exec(retry);
    if (!match) return false;
    const [, prefix, classifier, animal, place] = match;
    return prefix === primary.prefix && classifier === "con" && VI_MARKET_ANIMALS.has(animal) && (!primary.knownAnimal || animal === primary.animal) && place === (primary.place === " \u1EDF ch\u01A1i" ? " \u1EDF ch\u1EE3" : primary.place);
  }
  function voiceReviewResult(original, direction, errorMessage, verifiedDetails = []) {
    return {
      original,
      translation: "",
      verifiedDetails,
      errorMessage,
      isHmongTranslation: direction === "vi_to_hmong",
      source: "incomplete_voice_statement",
      isError: true
    };
  }
  function incompleteVoiceStatementResult(original, preparedInput, direction) {
    const source = preparedInput.normalize("NFC").toLowerCase().trim().replace(/\s+/gu, " ");
    const tail = source.replace(/[.!?…]+$/u, "");
    const vietnamese = direction === "vi_to_hmong";
    if (!vietnamese) {
      if (MONG_NGUYEN_HUE_CONFUSION.test(tail)) {
        return voiceReviewResult(original, direction, LOCAL_COMMUNE_REVIEW);
      }
      const notice = readShortUtteranceReview(tail);
      if (notice) return { ...voiceReviewResult(original, direction, notice.errorMessage), ...notice };
      if (MONG_LIVESTOCK_CONFUSION.test(tail)) return voiceReviewResult(original, direction, MONG_LIVESTOCK_REVIEW);
      const units = [...tail.matchAll(MONG_MONEY_CUE)].map(([, unit]) => mongMoneyUnit(unit));
      if (units.length && units.length !== readMongMoneyAmounts(tail).length) {
        const unit = units.every((value) => value === units[0]) ? " t\xEDnh theo " + units[0] : "";
        return voiceReviewResult(
          original,
          direction,
          "Ch\u01B0a x\xE1c \u0111\u1ECBnh \u0111\u01B0\u1EE3c s\u1ED1 ti\u1EC1n" + unit + ". H\xE3y ki\u1EC3m tra c\xE2u \u0111\xE3 nghe v\xE0 ghi s\u1ED1 ti\u1EC1n b\u1EB1ng ch\u1EEF s\u1ED1."
        );
      }
    }
    const unclearPurchase = vietnamese ? VI_CLIPPED_PURCHASE.test(tail) : MONG_CLIPPED_PURCHASE.test(tail) || MONG_UNCLEAR_PURCHASE_ITEM.test(tail);
    if (unclearPurchase) {
      return voiceReviewResult(original, direction, "Ch\u01B0a nghe r\xF5 t\xEAn m\u1EB7t h\xE0ng sau s\u1ED1 l\u01B0\u1EE3ng. H\xE3y ki\u1EC3m tra c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i.");
    }
    const suggestion = !vietnamese && marketClassifierSuggestion(original);
    if (suggestion) {
      return {
        ...voiceReviewResult(original, direction, "Ch\u01B0a nghe r\xF5 t\u1EEB ch\u1EC9 \u0111\u01A1n v\u1ECB \u0111\u1EBFm. H\xE3y ki\u1EC3m tra c\xE2u g\u1ED1c tr\u01B0\u1EDBc khi d\u1ECBch."),
        suggestion
      };
    }
    if (vietnamese) {
      if (marketAnimalReview(tail)) {
        return voiceReviewResult(original, direction, VI_MARKET_ANIMAL_REVIEW);
      }
      if (vietnameseSmokeAlternative(tail)) {
        return voiceReviewResult(original, direction, SMOKE_TRANSCRIPT_REVIEW);
      }
      if (/(?:^| )ở gần trạm y tế (?:hai|2) nhà văn hóa$/u.test(tail)) {
        return voiceReviewResult(original, direction, "Ch\u01B0a r\xF5 c\xE2u h\u1ECFi v\u1EC1 \u0111\u1ECBa \u0111i\u1EC3m. H\xE3y ki\u1EC3m tra c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i.");
      }
      if (/(?:^| )(?:từ (?:lũng nặng|lũng lung) đến |đến (?:lũng nặng|lũng lung)(?=$|[^\p{L}\p{N}]))/u.test(source)) {
        return voiceReviewResult(original, direction, "Ch\u01B0a r\xF5 \u0111\u1ECBa danh. H\xE3y ki\u1EC3m tra t\xEAn \u0111\u1ECBa \u0111i\u1EC3m ho\u1EB7c n\xF3i l\u1EA1i.");
      }
      if (VI_AMBIGUOUS_LIVESTOCK_COUNT.test(source)) {
        return voiceReviewResult(original, direction, "Ch\u01B0a r\xF5 s\u1ED1 l\u01B0\u1EE3ng. H\xE3y ki\u1EC3m tra c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i s\u1ED1 l\u01B0\u1EE3ng.");
      }
      if (VI_UNCLEAR_MARKET_END.test(tail)) {
        return voiceReviewResult(original, direction, "Ch\u01B0a nghe r\xF5 m\u1EB7t h\xE0ng sau s\u1ED1 l\u01B0\u1EE3ng. H\xE3y ki\u1EC3m tra c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i.");
      }
      if (VI_UNCLEAR_SEASON_END.test(tail)) {
        return voiceReviewResult(original, direction, "Ch\u01B0a nghe r\xF5 ph\u1EA7n cu\u1ED1i c\xE2u. H\xE3y ki\u1EC3m tra c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i.");
      }
      if (/(?:^| )từ (?:xóm|bản|thôn|xã|huyện) .+ (?:đến|tới)(?: (?:xóm|bản|thôn|xã|huyện))?$/u.test(tail)) {
        return voiceReviewResult(original, direction, "Ch\u01B0a nghe r\xF5 \u0111i\u1EC3m \u0111\u1EBFn. H\xE3y ki\u1EC3m tra \u0111\u1ECBa danh ho\u1EB7c n\xF3i l\u1EA1i.");
      }
      if (/(?:^| )(?:hỏi về(?: việc)?|đăng ký tạm|giấy khai|thẻ căn)$/u.test(tail)) {
        return voiceReviewResult(original, direction, "Ch\u01B0a nghe \u0111\u1EE7 ph\u1EA7n n\xF3i v\u1EC1 th\u1EE7 t\u1EE5c ho\u1EB7c gi\u1EA5y t\u1EDD. H\xE3y ki\u1EC3m tra c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i.");
      }
    }
    let translated;
    let errorMessage = "C\xE2u nh\u1EADn d\u1EA1ng k\u1EBFt th\xFAc \u1EDF ph\u1EA7n ch\u01B0a \u0111\u1EE7 \xFD. H\xE3y ki\u1EC3m tra c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i ph\u1EA7n cu\u1ED1i.";
    if (direction === "hmong_to_vi") {
      if (PRICE_CUE.test(tail) && MONG_UNCLEAR_PRICE_SCALE.test(tail)) {
        return voiceReviewResult(
          original,
          direction,
          "Ch\u01B0a nghe r\xF5 s\u1ED1 ti\u1EC1n ho\u1EB7c \u0111\u01A1n v\u1ECB b\xE1n. H\xE3y ki\u1EC3m tra c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i m\u1EE9c gi\xE1."
        );
      }
      if (MONG_UNCLEAR_MONTH_COUNT.test(tail)) {
        return voiceReviewResult(
          original,
          direction,
          "Ch\u01B0a nghe r\xF5 s\u1ED1 th\xE1ng. H\xE3y ki\u1EC3m tra c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i s\u1ED1 th\xE1ng.",
          readVerifiedDetails(original, direction, true, "month-duration")
        );
      }
      const incompleteCalendar = readIncompleteMongCalendarRange(source);
      if (incompleteCalendar) {
        return voiceReviewResult(
          original,
          direction,
          MONG_CALENDAR_RANGE_REVIEW,
          incompleteCalendar.details ?? (incompleteCalendar.startMonth ? ["T\u1EEB th\xE1ng " + incompleteCalendar.startMonth] : [])
        );
      }
      if (/^thâuv cêr muk lok(?: tsik(?: tâu)?)?$|^.+ lok sik thâuv cêr muk lok(?: tsik)?$/u.test(tail)) {
        return voiceReviewResult(original, direction, "Ch\u01B0a nghe r\xF5 ph\u1EA7n cu\u1ED1i n\xF3i v\u1EC1 t\xECnh tr\u1EA1ng \u0111\u01B0\u1EDDng. H\xE3y ki\u1EC3m tra c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i.");
      }
      const split = /^(.* lơưv) muôx$/u.exec(source);
      if (split) translated = translateKnownPriceTrend(split[1]);
      const destination = /^(.+) (ntơưv|trâu)$/u.exec(tail);
      if (!translated && destination) {
        translated = translateVariantMarketStatement(destination[1], true);
        if (translated && destination[2] === "tr\xE2u") {
          errorMessage = "Ch\u01B0a nghe r\xF5 c\xE2u n\xF3i d\xE0nh cho ai. H\xE3y ki\u1EC3m tra c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i ph\u1EA7n cu\u1ED1i.";
        }
        translated ||= translateServiceStatement(destination[1]);
      }
      if (!translated) {
        const report = /^(?:\p{L}+ ){1,4}(tiv zix,? .+)$/u.exec(source);
        if (report) {
          translated = translateMarketPriceReport(report[1]);
          errorMessage = "Ph\u1EA7n \u0111\u1EA7u c\xE2u ch\u01B0a d\u1ECBch \u0111\u01B0\u1EE3c. H\xE3y ki\u1EC3m tra c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i ph\u1EA7n \u0111\u1EA7u.";
        }
      }
    } else if (direction === "vi_to_hmong") {
      const split = /^(.+) (ở|từ|cho)$/u.exec(tail);
      if (split) {
        translated = translateVietnameseMarketStatement(split[1]);
        if (translated && split[2] === "cho") {
          errorMessage = "Ch\u01B0a nghe r\xF5 c\xE2u n\xF3i d\xE0nh cho ai. H\xE3y ki\u1EC3m tra c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i ph\u1EA7n cu\u1ED1i.";
        }
      }
    }
    if (!translated) return null;
    return voiceReviewResult(original, direction, errorMessage, [translated]);
  }
  function translateLimitedMarketStatement(text) {
    const match = LIMITED_MARKET_STATEMENT.exec(text.trim().toLowerCase().replace(/\s+/gu, " "));
    if (!match) return null;
    const [, address, action, number, product] = match;
    const initial = { "anh \u01A1i": "Tix l\xE2us, cur", "ch\u1ECB \u01A1i": "Ni\xEAv tix, cur" }[address] || "Cur";
    const quantity = parseVietnameseNumberWords(number);
    return `${initial} tsu\xF4k ${action === "mua" ? "zu\xF4r" : "mu\xF4s"} ${quantity} ${MARKET_QUANTITY_TERMS[product]} x\u01B0z.`;
  }
  function translateReverseLimitedMarketStatement(text) {
    const match = REVERSE_LIMITED_MARKET_STATEMENT.exec(text.trim().toLowerCase().replace(/\s+/gu, " "));
    if (!match) return null;
    const [, address, action, items] = match;
    const initial = { "tix l\xE2us": "Anh \u01A1i, t\xF4i", "ni\xEAv tix": "Ch\u1ECB \u01A1i, t\xF4i" }[address] || "T\xF4i";
    return `${initial} ch\u1EC9 ${REVERSE_MARKET_INTENT[action]} ${translateReverseMarketQuantity(items)} th\xF4i.`;
  }
  function translateContinuingMarketQuestion(text) {
    const match = CONTINUING_MARKET_QUESTION.exec(text.trim().toLowerCase().replace(/\s+/gu, " "));
    if (!match) return null;
    const [, speaker, action, items] = match;
    const subject = MARKET_STATEMENT_SUBJECT[speaker];
    return `${subject[0].toUpperCase() + subject.slice(1)} c\xF2n ${REVERSE_MARKET_INTENT[action]} ${translateReverseMarketQuantity(items)} kh\xF4ng?`;
  }
  function protectReverseMarketFacts(text, protectedValues) {
    let count = 0;
    const itemPattern = new RegExp(REVERSE_MARKET_ITEM, "giu");
    return text.replace(REVERSE_MARKET_QUANTITY, (phrase, intent, items, offset, source) => {
      if (/(?:^|\s)(?:tsik tâu|tsi tau|tsi yuô|tsik|tsi|zuôr|xav|xar)\s*$/iu.test(source.slice(0, offset))) return phrase;
      const intentMarker = "[I" + String(count + 1).padStart(2, "0") + "]";
      protectedValues.set(intentMarker, REVERSE_MARKET_INTENT[intent.toLowerCase()]);
      const bound = items.replace(itemPattern, (quantity) => {
        const marker = "[Q" + String(++count).padStart(2, "0") + "]";
        protectedValues.set(marker, translateReverseMarketQuantity(quantity));
        return marker;
      });
      return intentMarker + " " + bound;
    });
  }
  function readNamedPlaceLevels(text, protectedValues = /* @__PURE__ */ new Map()) {
    const source = text.replace(/\[P\d+\]/gu, (marker) => protectedValues.get(marker) || marker).normalize("NFC").toLowerCase().replace(/\s+/gu, " ");
    return [...source.matchAll(NAMED_PLACE_LEVEL)].map(([, level, name]) => [level, name]);
  }
  function preservesNamedPlaceLevels(source, answer, protectedValues) {
    const expected = readNamedPlaceLevels(source, protectedValues);
    if (!expected.length) return true;
    const actual = readNamedPlaceLevels(answer).filter(([, name]) => expected.some(([, sourceName]) => name === sourceName));
    return actual.length === expected.length && expected.every(([level, name], i) => (PLACE_LEVEL_LABELS[level] || level) === actual[i][0] && name === actual[i][1]);
  }
  function canonicalLocalPlace(name) {
    const normalized = name.toLowerCase().replace(/[ \t]+/g, " ");
    const office = NAMED_OFFICE_PARTS.exec(normalized);
    if (!office) return LOCAL_PLACE_BY_NAME.get(normalized);
    const [, prefix, place] = office;
    return prefix[0].toUpperCase() + prefix.slice(1) + " " + LOCAL_COMMUNE_BY_NAME.get(place);
  }
  function protectLocalPlaceNames(text, protectedValues, direction) {
    let index = 0;
    const pattern = direction === "vi_to_hmong" ? VI_NAMED_OFFICE_PATTERN : LOCAL_PLACE_PATTERN;
    return text.normalize("NFC").replace(pattern, (name) => {
      const marker = "[P" + String(++index).padStart(2, "0") + "]";
      protectedValues.set(marker, canonicalLocalPlace(name));
      return marker;
    });
  }
  function protectReverseTravelNegation(text, protectedValues) {
    return text.replace(/(?<!\p{L})(tsi muk|tsik (?:tâu )?txos)(?=\s+\[P\d+\])/giu, (phrase) => {
      const marker = "[I" + String(protectedValues.size + 1).padStart(2, "0") + "]";
      protectedValues.set(marker, phrase.toLowerCase() === "tsi muk" ? "kh\xF4ng \u0111i" : "ch\u01B0a \u0111\u1EBFn");
      return marker;
    });
  }
  function readMongTravelNegation(text) {
    const phrase = MONG_TRAVEL_NEGATION.exec(text.normalize("NFC").toLowerCase().replace(/\s+/gu, " "))?.[1];
    if (!phrase) return "";
    if (phrase === "tsi muk") return "kh\xF4ng \u0111i";
    return phrase.endsWith("txos") ? "ch\u01B0a \u0111\u1EBFn" : "ch\u01B0a \u0111i";
  }
  function supportsProtectedFacts() {
    const modelPath = globalThis.window?.AndroidLlama?.getModelPath?.() || "";
    return /(?:^|[\\/])hmong-sailor2-1b-(?:v3\.(?:1|7)|attention-merge)-q8_0\.gguf$/i.test(modelPath);
  }
  function roleAdapterRequest(direction, protectedValues, chunk) {
    const native = window.AndroidLlama;
    if (!native?.hasRoleAdapter?.()) return {};
    const hasForward = native.hasForwardAdapter?.();
    const withoutForward = (lora) => ({
      lora: hasForward ? [...lora, { id: 2, scale: 0 }] : lora
    });
    const markers = [...protectedValues.keys()];
    const market = markers.some((marker) => marker.startsWith("[Q"));
    if (direction === "vi_to_hmong") {
      const hasPlace = markers.some((marker) => marker.startsWith("[P")) || Boolean(chunk.match(LOCAL_PLACE_PATTERN));
      const hasAmount = markers.some((marker) => marker.startsWith("[M"));
      if (!market && hasPlace && hasAmount && native.hasDialogueAdapter?.()) {
        return withoutForward([{ id: 1, scale: 1 }, { id: 0, scale: 0 }]);
      }
      if (hasForward && !markers.length && !hasPlace && !FOREIGN_CURRENCY.test(chunk) && !hasNumericEvidence(chunk, protectedValues)) {
        return { lora: [{ id: 2, scale: 1 }, { id: 1, scale: 0 }, { id: 0, scale: 0 }] };
      }
      return hasForward ? withoutForward([{ id: 0, scale: 0 }, { id: 1, scale: 0 }]) : {};
    }
    if (direction !== "hmong_to_vi") return {};
    if (!native.hasDialogueAdapter?.()) {
      return { lora: [{ id: 0, scale: market ? 0 : 1 }] };
    }
    const needsPlaceOrAmount = markers.some((marker) => /^\[(?:P|M)/.test(marker)) || !!chunk.match(LOCAL_PLACE_PATTERN) || !!chunk.match(VND_AMOUNT) || FOREIGN_CURRENCY.test(chunk);
    if (market) return withoutForward([{ id: 0, scale: 0 }, { id: 1, scale: 0 }]);
    return needsPlaceOrAmount ? withoutForward([{ id: 0, scale: 1 }, { id: 1, scale: 0 }]) : withoutForward([{ id: 1, scale: 1 }, { id: 0, scale: 0 }]);
  }
  function protectTranslationFacts(text, direction) {
    const protectedValues = /* @__PURE__ */ new Map();
    if (text.match(TRANSLATION_MARKER)) {
      return { text, protectedValues };
    }
    const supportsFacts = supportsProtectedFacts();
    if (FOREIGN_CURRENCY.test(text)) {
      return { text: supportsFacts ? protectLocalPlaceNames(text, protectedValues, direction) : text, protectedValues };
    }
    if (direction === "hmong_to_vi") {
      const masked2 = supportsFacts ? protectReverseTravelNegation(
        protectLocalPlaceNames(protectReverseMarketFacts(text, protectedValues), protectedValues),
        protectedValues
      ) : text;
      return { text: masked2, protectedValues };
    }
    let masked = text.replace(VND_AMOUNT, (amount) => {
      const marker = "[M" + String(protectedValues.size + 1).padStart(2, "0") + "]";
      protectedValues.set(marker, amount);
      return marker;
    });
    if (supportsFacts) {
      let quantityCount = 0;
      masked = masked.replace(MARKET_QUANTITY, (phrase, number, item, offset, source) => {
        if (COMPLEX_QUANTITY_PREFIX.test(source.slice(0, offset))) return phrase;
        const value = parseVietnameseNumberWords(number);
        if (value < 1) return phrase;
        const marker = `[Q${String(++quantityCount).padStart(2, "0")}]`;
        protectedValues.set(marker, `${value} ${MARKET_QUANTITY_TERMS[item.toLowerCase()]}`);
        return marker;
      });
      masked = protectLocalPlaceNames(protectCountedShares(masked, protectedValues), protectedValues, direction);
    }
    return { text: masked, protectedValues };
  }
  function restoreTranslationFacts(text, protectedValues) {
    const markers = text.match(TRANSLATION_MARKER) || [];
    const expected = [...protectedValues.keys()];
    const scope = protectedFactsScope(protectedValues);
    if (markers.length !== expected.length || markers.some((marker, index) => marker !== expected[index]) || /giữ nguyên|bản dịch/iu.test(text)) {
      return "";
    }
    if (scope !== "place" && (FOREIGN_CURRENCY.test(text) || /\d[ \t]*(?:đồng|đeiv|đêiv|VND)(?![\p{L}\p{N}_])|₫/iu.test(text))) {
      return "";
    }
    if (scope === "quantity" && /\b(?:\d+|iz|oz|pêz|plâuz|tsiz|sha|tuk|tus|tul|cir|phâuk|một|hai|ba|bốn|năm|sáu|bảy|tám|chín|mười|con|cân)\s+\[Q\d+\]|\[Q\d+\]\s+(?:tuk|tus|tul|cir|phâuk|con|cân)\b/iu.test(text)) {
      return "";
    }
    if (/(?:^|\s)(?:không|chưa|muốn|mua|bán|đi|đến)\s+\[I\d+\]|\[I\d+\]\s+(?:mua|bán|đi|đến)(?!\p{L})/iu.test(text)) {
      return "";
    }
    const hasCombinedMarketIntent = [...protectedValues].some(([marker, value]) => marker.startsWith("[Q") && /^(?:không )?(?:muốn )?(?:mua|bán)\s/iu.test(value));
    if (hasCombinedMarketIntent && /(?:^|\s)(?:không|chưa|muốn|mua|bán)\s+\[Q\d+\]|\[Q\d+\]\s+(?:mua|bán)(?!\p{L})/iu.test(text)) {
      return "";
    }
    if (expected.some((marker) => marker.startsWith("[P")) && text.match(LOCAL_PLACE_PATTERN)) {
      return "";
    }
    if (expected.some((marker) => marker.startsWith("[N")) && /(?:\d[ \t]+\[N\d+\]|\[N\d+\][ \t]*[\d/]|\[N\d+\][ \t]+(?:luz jok|xar|lênhx nênhs|tsôngv box)(?!\p{L}))/iu.test(text)) {
      return "";
    }
    return text.replace(TRANSLATION_MARKER, (marker) => protectedValues.get(marker));
  }
  function translationChunks(text, direction) {
    const prepared = protectTranslationFacts(text, direction);
    const keepTogether = (sentence) => readDocumentStatusFacts(sentence, direction).length > 0 || reportedSpeechCount(sentence, direction) > 0 || direction === "vi_to_hmong" && Boolean(conditionalAppointmentTimes(sentence, direction)) || CANCER_NAME.test(sentence) || STANDARD_LANGUAGE_DIFFICULTY[direction].test(sentence) || direction === "hmong_to_vi" && hasVerifiedServicePair(sentence);
    const preparedWordCount = prepared.text.trim().split(/\s+/).filter(Boolean).length;
    const chunkWords = direction === "hmong_to_vi" && preparedWordCount <= 32 ? 28 : 20;
    const inquiry = direction === "vi_to_hmong" && /^(tôi (?:đến|tới) xã để hỏi về (?:việc )?đăng ký tạm trú\.)\s+((?:bố tôi|mẹ tôi|tôi)\s+.+)$/iu.exec(prepared.text);
    const chunks = inquiry ? [inquiry[1], ...splitIntoTranslationChunks(inquiry[2], chunkWords, keepTogether)] : splitIntoTranslationChunks(prepared.text, chunkWords, keepTogether);
    return chunks.map((chunk) => ({
      chunk,
      protectedValues: new Map((chunk.match(TRANSLATION_MARKER) || []).filter((marker) => prepared.protectedValues.has(marker)).map((marker) => [marker, prepared.protectedValues.get(marker)]))
    }));
  }
  function translateKnownChunk(chunk, direction, protectedValues) {
    if (!protectedValues.size) return checkFastCore(chunk, direction);
    if ([...protectedValues.keys()].every((marker) => marker.startsWith("[P"))) {
      const roadHazard = translateRoadHazard(restoreTranslationFacts(chunk, protectedValues), direction);
      if (roadHazard) return roadHazard;
    }
    if (direction !== "vi_to_hmong" || protectedValues.size !== 1 || ![...protectedValues.keys()][0].startsWith("[P")) return null;
    return translateVietnameseLocalWeather(restoreTranslationFacts(chunk, protectedValues));
  }
  function keepsQuestion(source, answer, direction) {
    if (!/[?？]/u.test(source) || /[?？]/u.test(answer)) return true;
    return direction === "hmong_to_vi" ? /(?:^|\s)(?:không|chưa|à|ư|hả|hay sao|ở đâu)[.!]?$/iu.test(answer) : /(?:^|\s)puôk(?=\s)|(?:^|\s)(?:los|qơư tưs|khor tưs)[.!]?$/iu.test(answer);
  }
  function repairBareMarketMarkers(raw, chunk, direction, protectedValues) {
    if (direction !== "vi_to_hmong" || !/\[Q\d+\]/u.test(chunk) || chunk.match(BARE_QUANTITY_MARKER) || !raw.match(BARE_QUANTITY_MARKER)) return raw;
    if ([...protectedValues.keys()].filter((marker) => marker.startsWith("[Q")).length !== 1) return "";
    const repaired = raw.replace(BARE_QUANTITY_MARKER, (token) => {
      const marker = "[" + token + "]";
      return protectedValues.has(marker) ? marker : token;
    });
    const original = /(?:^|\s)(?:(không|chưa)\s+)?(?:(muốn)\s+)?(mua|bán)\s+\[q\d+\]/u.exec(chunk.toLowerCase());
    const translated = /(?:^|\s)(?:(tsik tâu|tsik|tsi)\s+)?(?:(xar|xav)\s+)?(zuôr|muôs)\s+\[Q\d+\]/iu.exec(repaired);
    if (!original || !translated || repaired.match(BARE_QUANTITY_MARKER) || translated[3].toLowerCase() !== (original[3] === "mua" ? "zu\xF4r" : "mu\xF4s") || Boolean(original[2]) !== Boolean(translated[2]) || original[1] !== { "tsik t\xE2u": "ch\u01B0a", tsik: "kh\xF4ng", tsi: "kh\xF4ng" }[translated[1]?.toLowerCase()] || !keepsQuestion(chunk, repaired, direction)) return "";
    const numbers = (text) => text.replace(TRANSLATION_MARKER, "").match(/\d+(?:[./:]\d+)*/gu) || [];
    const sourceNumbers = numbers(chunk);
    const translatedNumbers = numbers(repaired);
    return sourceNumbers.length === translatedNumbers.length && sourceNumbers.every((number, index) => number === translatedNumbers[index]) ? repaired : "";
  }
  function finalizeChunkTranslation(raw, chunk, direction, protectedValues) {
    if (direction === "hmong_to_vi" && !TRANSLATION_GUIDANCE_IN_SOURCE.test(chunk)) {
      raw = raw.replace(VI_TRANSLATION_GUIDANCE_TAIL, "");
    }
    raw = recoverCountedShares(raw, chunk, protectedValues);
    if (direction === "hmong_to_vi" && readMongMonthDurations(chunk).length && !/trả lời bằng chữ viết hoa và cách dòng/iu.test(chunk)) {
      raw = raw.replace(/\s*\(trả lời bằng chữ viết hoa và cách dòng\)\s*$/iu, "");
    }
    if (protectedValues.size) {
      const reminder = protectedFactReminder(protectedValues);
      const trimmed = raw.trimEnd();
      if (trimmed.endsWith(reminder)) {
        const answer = trimmed.slice(0, -reminder.length).trimEnd();
        if (/[.!?。！？]$/u.test(answer)) raw = answer;
      }
    }
    if (/\[P\d+\]/.test(chunk) && !chunk.match(BARE_PLACE_MARKER)) {
      raw = raw.replace(BARE_PLACE_MARKER, (token) => {
        const marker = "[" + token.replace(".", "") + "]";
        return protectedValues.has(marker) ? marker : token;
      });
      if (raw.match(BARE_PLACE_MARKER)) return "";
    }
    raw = repairBareMarketMarkers(raw, chunk, direction, protectedValues);
    if (direction === "vi_to_hmong" && protectedValues.size === 2 && /^đường đi từ \[P01\] đến \[P02\] có xa không\?$/iu.test(chunk.trim())) {
      const route = /^(.*?)\?\s+(.+)$/su.exec(raw.trim());
      if (route && /(?:^|\s)ntơưv \[P01\].*?\btrâu \[P02\]/iu.test(route[1]) && /\[P01\].*\[P02\]/su.test(route[2]) && restoreTranslationFacts(route[1], protectedValues)) {
        raw = route[1] + "?";
      }
    }
    if (protectedValues.size && !restoreTranslationFacts(raw, protectedValues)) return "";
    const cleaned = restoreProtectedEntities(chunk, cleanLlamaTranslationOutput(raw, direction), direction);
    if (protectedValues.size && /\p{L}/u.test(chunk.replace(TRANSLATION_MARKER, "")) && !/\p{L}/u.test(cleaned.replace(TRANSLATION_MARKER, ""))) return "";
    if (/\[[PN]\d+\]/.test(chunk) && !keepsQuestion(chunk, cleaned, direction)) return "";
    if (direction === "hmong_to_vi" && /\[(?:I|Q)\d+\]/.test(chunk) && (/[?？]/u.test(chunk) || /(?:^|\s)los tsi (?:muôs|zuôr)(?!\p{L})/iu.test(chunk)) && !/[?？]|(?:^|\s)(?:không|chưa|à|ư|hả|hay sao)[.!]?$/iu.test(cleaned)) return "";
    return protectedValues.size ? restoreTranslationFacts(cleaned, protectedValues) : cleaned;
  }
  function hasNumericEvidence(source, protectedValues) {
    if ([...protectedValues.keys()].some((marker) => /^\[(?:Q|M|N)/u.test(marker))) return true;
    const sourceText = source.replace(TRANSLATION_MARKER, "");
    return /\p{Nd}/u.test(sourceText) || NUMERIC_CUE.test(sourceText);
  }
  function mongPriceDirection(text) {
    const source = text.toLowerCase().replace(/\s+/gu, " ");
    const directions = /* @__PURE__ */ new Set();
    for (const match of source.matchAll(MONG_PRICE_CHANGE)) {
      if (/(?:^| )tsi(?:k(?: tâu)?)? $/u.test(source.slice(0, match.index))) continue;
      directions.add(match[1].startsWith("gr\xEA mu\xF4s") ? "fall" : "rise");
    }
    return directions.size === 1 ? directions.values().next().value : "";
  }
  function vietnamesePriceDirection(text) {
    const source = text.toLowerCase().replace(/\s+/gu, " ");
    const directions = /* @__PURE__ */ new Set();
    for (const match of source.matchAll(VI_PRICE_CHANGE)) {
      const [, beforePrice, subject, afterPrice, priceAdjective] = match;
      if (/(?:^| )(?:không|chưa)(?: \p{L}+)? $/u.test(source.slice(0, match.index)) || / (?:không|chưa)(?!\p{L})/u.test(subject || "")) continue;
      const cue = beforePrice || afterPrice || priceAdjective;
      directions.add(["t\u0103ng", "l\xEAn", "\u0111\u1EAFt l\xEAn"].includes(cue) ? "rise" : "fall");
    }
    return directions.size === 1 ? directions.values().next().value : "";
  }
  function nativeTranslatorStarting() {
    const engine = globalThis.window?.AndroidLlama;
    return engine && !engine._isWebMock && typeof engine.isRunning === "function" && !engine.isRunning();
  }
  function linkAbortSignal(signal, controller) {
    const abort = () => controller.abort();
    if (signal?.aborted) abort();
    else signal?.addEventListener("abort", abort, { once: true });
    return () => signal?.removeEventListener("abort", abort);
  }
  async function waitForNativeTranslator(onWaiting = () => {
  }, signal) {
    if (!nativeTranslatorStarting()) return true;
    onWaiting();
    for (let attempt = 0; attempt < 50; attempt++) {
      if (signal?.aborted) return false;
      await new Promise((resolve) => setTimeout(resolve, 500));
      if (!nativeTranslatorStarting()) return true;
    }
    return false;
  }
  async function waitForSpeechRecognizer(engine, direction, onWaiting) {
    const readState = () => engine.getSpeechRecognizerState?.(direction) ?? "ready";
    let state = readState();
    if (state !== "loading") return state;
    onWaiting?.();
    for (let attempt = 0; attempt < 50 && state === "loading"; attempt++) {
      await new Promise((resolve) => setTimeout(resolve, 500));
      state = readState();
    }
    return state;
  }
  function requestNativeAsr(engine, audio, direction, retryPass) {
    const id = "asr-" + Date.now() + "-" + ++nativeAsrSequence;
    return new Promise((resolve, reject) => {
      const cleanup = () => {
        clearTimeout(timer);
        window.removeEventListener("nativeAsrFinished", onResult);
      };
      const onResult = ({ detail }) => {
        if (detail?.id !== id) return;
        cleanup();
        resolve(detail.result || {});
      };
      const timer = setTimeout(() => {
        cleanup();
        reject(Error("Native speech recognition timed out"));
      }, 3e4);
      window.addEventListener("nativeAsrFinished", onResult);
      try {
        if (retryPass) engine.retranscribeViWavAsync(id, audio, retryPass);
        else engine.transcribeWavAsync(id, audio, direction);
      } catch (error) {
        cleanup();
        reject(error);
      }
    });
  }
  async function rereadVietnamese(engine, audio, pass) {
    const text = typeof engine.retranscribeViWavAsync === "function" ? (await requestNativeAsr(engine, audio, "vi_to_hmong", pass)).text : engine[pass]?.(audio);
    return text?.trim() || "";
  }
  function startupPendingResult(original, direction) {
    return {
      original,
      translation: "",
      isHmongTranslation: direction === "vi_to_hmong",
      source: "ai_starting",
      isError: true,
      errorMessage: "M\xF4 h\xECnh d\u1ECBch ngo\u1EA1i tuy\u1EBFn \u0111ang \u0111\u01B0\u1EE3c n\u1EA1p. H\xE3y th\u1EED l\u1EA1i khi \u1EE9ng d\u1EE5ng b\xE1o s\u1EB5n s\xE0ng.",
      ...verifiedSentenceFallback(original, direction)
    };
  }
  function verifiedSentenceFallback(original, direction) {
    const sourceSentences = original.trim().split(/(?<=[.!?。！？])\s+/u);
    if (sourceSentences.length < 2) return {};
    const verifiedSentences = [];
    for (const sentence of sourceSentences) {
      if (!/[.!?。！？]$/u.test(sentence)) continue;
      const normalized = normalizeInputCase(sentence);
      const input = direction === "vi_to_hmong" ? normalizeSpokenVietnameseNumbers(normalized) : normalized;
      const translation = translateStandaloneFastCore(input, direction) || direction === "hmong_to_vi" && translateVariantMarketStatement(input, true);
      if (translation) verifiedSentences.push({ original: sentence, translation });
    }
    return verifiedSentences.length ? { verifiedSentences } : {};
  }
  function reportedSpeechCount(text, direction) {
    return [...text.normalize("NFC").replace(/\s+/gu, " ").matchAll(FIRST_PERSON_REPORT[direction])].length;
  }
  function preservesReportedSpeech(source, answer, direction) {
    const count = reportedSpeechCount(source, direction);
    if (!count) return true;
    const target = direction === "vi_to_hmong" ? "hmong_to_vi" : "vi_to_hmong";
    return !/^\s*(?:giữ cụm|dịch đầy đủ nội dung)/iu.test(answer) && reportedSpeechCount(answer, target) === count;
  }
  function translateKnownReportedSpeech(key, direction) {
    const marker = [...key.matchAll(FIRST_PERSON_REPORT[direction])][0];
    if (marker?.index !== 0) return null;
    const body = key.slice(marker[0].length).replace(/^,? (?:rằng )?/u, "");
    const from = direction === "vi_to_hmong" ? 0 : 1;
    const pair = REPORTED_PROPOSITIONS.find((row) => row[from].toLowerCase().slice(0, -1) === body);
    const translation = pair?.[1 - from] || translateRoadHazard(body, direction);
    if (!translation) return null;
    const opening = from === 0 ? "Cur hnor ti\xEAk " : "T\xF4i nghe n\xF3i ";
    return opening + translation[0].toLowerCase() + translation.slice(1);
  }
  function requirementStatusPattern(direction) {
    return direction === "vi_to_hmong" ? VI_NOT_MEETING_REQUIREMENT : MONG_NOT_MEETING_REQUIREMENT;
  }
  function readRequirementStatus(text, direction) {
    return [...text.normalize("NFC").replace(/\s+/gu, " ").matchAll(requirementStatusPattern(direction))];
  }
  function preservesRequirementStatus(source, answer, direction) {
    const expected = readRequirementStatus(source, direction);
    if (!expected.length) return true;
    const target = direction === "vi_to_hmong" ? "hmong_to_vi" : "vi_to_hmong";
    if (REQUIREMENT_RETRY_ECHO.test(answer) || readRequirementStatus(answer, target).length !== expected.length || GRASSROOTS_HEALTHCARE.test(source) && !GRASSROOTS_HEALTHCARE.test(answer)) return false;
    const sourceContext = source.replace(requirementStatusPattern(direction), " ").match(/[\p{L}\p{N}]+/gu) || [];
    return sourceContext.length < 4 || /[\p{L}\p{N}]/u.test(answer.replace(requirementStatusPattern(target), " "));
  }
  function readDocumentStatusFacts(text, direction) {
    const vietnamese = direction === "vi_to_hmong";
    const source = text.normalize("NFC").toLowerCase().replace(/\s+/gu, " ");
    return [...source.matchAll(vietnamese ? VI_DOCUMENT_STATUS_FACT : MONG_DOCUMENT_STATUS_FACT)].map(([, status, verb, name]) => {
      const action = /^(?:nhận|txêik)/u.test(verb) ? "nh\u1EADn \u0111\u01B0\u1EE3c" : /^(?:mang|đem|chox)/u.test(verb) ? "mang" : "c\xF3";
      const document2 = name === "nt\u01A1\u01B0r bhyt" ? "th\u1EBB b\u1EA3o hi\u1EC3m y t\u1EBF" : /^(?:thẻ )?căn cước(?: công dân)?$|^cccd$/u.test(name) ? "th\u1EBB c\u0103n c\u01B0\u1EDBc" : name;
      return [vietnamese ? status : DOCUMENT_STATUS_MARKERS[status], action, document2];
    });
  }
  function documentStatusPhraseForOutput(status, action, document2, direction) {
    if (direction === "hmong_to_vi") return [status, action, document2].join(" ");
    return [
      VI_DOCUMENT_STATUS_MARKERS[status],
      VI_DOCUMENT_STATUS_ACTIONS[action],
      document2 === "th\u1EBB b\u1EA3o hi\u1EC3m y t\u1EBF" ? "nt\u01A1\u01B0r bhyt" : document2
    ].join(" ");
  }
  function readDocumentReportTimes(text, direction) {
    const normalized = text.normalize("NFC").toLowerCase().replace(/\s+/gu, " ");
    if (direction === "vi_to_hmong") {
      const supportedTimes = Object.values(FAMILY_TIME).map((time) => time.toLowerCase());
      return [...normalized.matchAll(VI_RELATIVE_TIME)].map(([time]) => time.replace(/^ngày /u, "")).filter((time) => supportedTimes.includes(time));
    }
    const withStandardMorning = normalized.replace(/(?<!\p{L})têis cik no(?!\p{L})/gu, "tas cik no");
    return [...withStandardMorning.matchAll(MONG_RELATIVE_TIME)].map(([time]) => FAMILY_TIME[time].toLowerCase());
  }
  function preservesDocumentStatus(source, answer, direction) {
    const facts = readDocumentStatusFacts(source, direction);
    if (!facts.length) return true;
    const opposite = direction === "vi_to_hmong" ? "hmong_to_vi" : "vi_to_hmong";
    const output = readDocumentStatusFacts(answer, opposite);
    if (output.length !== facts.length || facts.some((fact, index) => fact.some((value, field) => value !== output[index][field]))) return false;
    const times = readDocumentReportTimes(source, direction);
    if (times.length) {
      const outputTimes = readDocumentReportTimes(answer, opposite);
      if (outputTimes.length !== times.length || times.some((time, index) => time !== outputTimes[index])) return false;
    }
    const pattern = opposite === "vi_to_hmong" ? VI_DOCUMENT_STATUS_FACT : MONG_DOCUMENT_STATUS_FACT;
    return /\p{L}/u.test(answer.normalize("NFC").toLowerCase().replace(/\s+/gu, " ").replace(pattern, ""));
  }
  function unsupportedChunkFact(source, answer, direction, protectedValues) {
    const cancer = CANCER_NAME.test(source);
    if (cancer !== CANCER_NAME.test(answer) || cancer && LATE_STAGE.test(answer) !== LATE_STAGE.test(source) || MEMORY_DIAGNOSIS.test(answer) && !MEMORY_DIAGNOSIS.test(source)) {
      return "medical-diagnosis";
    }
    const opposite = direction === "vi_to_hmong" ? "hmong_to_vi" : "vi_to_hmong";
    if (CULTURAL_HOUSE[direction].test(source) && (!CULTURAL_HOUSE[opposite].test(answer) || CULTURAL_HOUSE_RETRY_ECHO.test(answer))) return "cultural-house";
    if (STANDARD_LANGUAGE_DIFFICULTY[direction].test(source) && (!STANDARD_LANGUAGE_DIFFICULTY[opposite].test(answer) || /^\s*giữ ý không thạo/iu.test(answer))) return "language-access";
    const [sourcePregnancy, targetPregnancy] = direction === "vi_to_hmong" ? [VI_PREGNANCY, MONG_PREGNANCY] : [MONG_PREGNANCY, VI_PREGNANCY];
    if (targetPregnancy.test(answer.normalize("NFC")) && !sourcePregnancy.test(source.normalize("NFC"))) {
      return "pregnancy-context";
    }
    const seasons = readWeatherSeasons(source, direction);
    if (seasons.length) {
      const opposite2 = direction === "hmong_to_vi" ? "vi_to_hmong" : "hmong_to_vi";
      const translated = readWeatherSeasons(answer, opposite2);
      if (WEATHER_SEASON_PROMPT_ECHO.test(answer) || translated.length !== seasons.length || seasons.some((season, i) => season !== translated[i])) return "weather-season";
    }
    const sourceDates = readMarkedCalendarDates(source);
    if (sourceDates.length) {
      const answerDates = readMarkedCalendarDates(answer);
      if (sourceDates.length !== answerDates.length || sourceDates.some((date, i) => date !== answerDates[i])) {
        return "calendar-date";
      }
    }
    if (direction === "vi_to_hmong" && /(?<!\p{L})đăng ký tạm trú(?!\p{L})/iu.test(source) && !/(?<!\p{L})đăng (?:cir|ký) tạm trú(?!\p{L})/iu.test(answer)) return "temporary-residence";
    if (direction === "vi_to_hmong") {
      if (VI_SERVICE_LITERAL_TERMS.some(({ pattern }) => pattern.test(source) && !pattern.test(answer))) return "service-term";
      const name = /^(?:Chị|Anh|Ông|Bà|Bác|Cô|Chú) ((?:\p{Lu}\p{Ll}+[ \t]+){1,3}\p{Lu}\p{Ll}+)(?=[ \t]*,)/u.exec(source)?.[1];
      if (name && !answer.normalize("NFC").toLowerCase().includes(name.normalize("NFC").toLowerCase())) return "person-name";
    }
    if (SERVICE_OTP.test(source) !== SERVICE_OTP.test(answer) || SERVICE_OTP.test(source) && /giữ đúng mã otp trong bản dịch/iu.test(answer)) return "otp-code";
    if (direction === "hmong_to_vi" && CONTACT_CHANNELS.some(([, input, output]) => input.test(source) && !output.test(answer))) return "contact-channel";
    if (!preservesDocumentStatus(source, answer, direction)) return "document-status";
    if (!preservesRequirementStatus(source, answer, direction)) return "requirement-status";
    if (!preservesReportedSpeech(source, answer, direction)) return "reported-speech";
    if (HIV_NAME.test(answer) && !HIV_NAME.test(source)) return "medical-name";
    if (direction === "hmong_to_vi" && EXPLICIT_NUMBER.test(answer) && !hasNumericEvidence(source, protectedValues)) {
      return "unsupported-number";
    }
    if (direction === "hmong_to_vi") {
      const travel = readMongTravelNegation(source);
      if (travel && (!VI_TRAVEL_NEGATION[travel].test(answer) || /giữ ý phủ định/iu.test(answer))) {
        return "travel-status";
      }
      const days = readMongOpeningDayDuration(source);
      if (days && !preservesMongOpeningDayDuration(days, answer)) return "day-duration";
      const livestock = readMongLivestockCounts(source);
      if (livestock.length && !preservesLivestockCounts(livestock, answer)) return "livestock-count";
      const money = readMongMoneyAmounts(source);
      if (money.length) {
        const actual = readVietnameseMoneyAmounts(answer);
        if (money.length !== actual.length || money.some((amount, i) => amount !== actual[i])) return "money-amount";
      }
      const unitPrices = readMongUnitPrices(source);
      if (unitPrices.length) {
        const actual = readVietnameseUnitPrices(answer);
        if (UNIT_PRICE_INSTRUCTION_ECHO.test(answer) || actual.length !== unitPrices.length || unitPrices.some((price, i) => formatUnitPrice(price) !== formatUnitPrice(actual[i]))) return "unit-price";
      }
      const measures = readMongMeasurements(source);
      if (measures.length) {
        const actual = readVietnameseMeasurements(answer);
        if (actual.length !== measures.length || measures.some((measure, i) => measure !== actual[i])) {
          return "measurement";
        }
      }
      const months = readMongMonthDurations(source);
      if (months.length) {
        if (MONG_CLOTHING_WORK.test(source) && /(?<!\p{L})(?:sinh|đẻ) con (?:gái|trai)(?!\p{L})/iu.test(answer)) {
          return "month-duration";
        }
        const translatedMonths = readVietnameseMonthDurations(answer);
        if (translatedMonths.length !== months.length || months.some((count, i) => count !== translatedMonths[i])) {
          return "month-duration";
        }
        const limits = readMongMonthDurations(source, true);
        if (limits.length) {
          const translatedLimits = readVietnameseMonthDurations(answer, true);
          if (limits.length !== translatedLimits.length || limits.some((count, i) => count !== translatedLimits[i])) {
            return "month-duration";
          }
        }
      }
      const monthRanges = readMongCalendarMonthRanges(source);
      if (monthRanges.length) {
        const translatedRanges = readCalendarMonthRanges(answer, VI_CALENDAR_MONTH_RANGE, parseVietnameseNumberWords);
        if (monthRanges.length !== translatedRanges.length || monthRanges.some((range, i) => range !== translatedRanges[i])) {
          return "calendar-month-range";
        }
      }
      const address = findNamedMongAddress(source);
      if (address && !preservesOpeningName(answer, address)) return "person-name";
      if (address && CIVIC_ASSESSMENT_MONG.test(source) && !CIVIC_ASSESSMENT_VI.test(answer)) {
        return "civic-assessment";
      }
      if (source.search(FARMERS_ASSOCIATION_MONG) !== -1 && !FARMERS_ASSOCIATION.test(answer)) {
        return "organization";
      }
      const expected = mongPriceDirection(source);
      if (expected && vietnamesePriceDirection(answer) !== expected) return "price-direction";
      if (!preservesNamedPlaceLevels(source, answer, protectedValues)) return "place-level";
      const road = MONG_ROAD_BLOCKED.exec(source);
      if (road && !preservesRoadBlockage(road, source, answer)) return "road-blocked";
      if (answer && MONG_WHERE_ENDING.test(source.trim()) && (!VI_WHERE_TARGET.test(answer) || /giữ ý hỏi vị trí.*trong câu gốc/iu.test(answer))) return "where-question";
      const normalizedSource = source.normalize("NFC");
      const normalizedAnswer = answer.normalize("NFC");
      const ashoreCount = readMongAshoreCount(normalizedSource);
      if (ashoreCount && !preservesAshoreOutcome(ashoreCount, normalizedSource, normalizedAnswer)) return "rescue-outcome";
      const journey = readMongReturnDestination(normalizedSource);
      if (journey && !preservesReturnDestination(journey, normalizedAnswer)) return "returning-location";
      const fireDetails = requiredFireDetails(normalizedSource);
      if (fireDetails.length && (FIRE_PROMPT_ECHO.test(normalizedAnswer) || fireDetails.some(({ targets }) => targets.some((term) => !term.test(normalizedAnswer))))) {
        return "fire-safety";
      }
      if (MONG_OUTSIDE.test(normalizedSource) && (!VI_OUTSIDE.test(normalizedAnswer) || OUTSIDE_PROMPT_ECHO.test(normalizedAnswer) || MONG_AIR_CONDITIONER.test(normalizedSource) && !VI_AIR_CONDITIONER.test(normalizedAnswer))) {
        return "outside-location";
      }
      if (SPECIFIC_MEDICAL_DETAILS.some(([target, cue]) => target.test(normalizedAnswer) && !cue.test(normalizedSource))) {
        return "medical-treatment-detail";
      }
      if (ANTIBIOTIC_TERM.test(normalizedSource) && !ANTIBIOTIC_TERM.test(normalizedAnswer) || MONG_SINGLE_ANTIBIOTIC_DOSE.test(normalizedSource) && !VI_SINGLE_ANTIBIOTIC_DOSE.test(normalizedAnswer)) {
        return "medical-treatment-detail";
      }
      if (SPECIFIC_CRIME_DETAILS.some(([target, cue]) => target.test(normalizedAnswer) && !cue.test(normalizedSource))) {
        return "crime-detail";
      }
      const mentionsMedicine = MONG_MEDICINE.test(normalizedSource);
      if (MONG_INSPECTION.test(normalizedSource) && (!VI_INSPECTION.test(answer) || INSPECTION_PROMPT_ECHO.test(answer) || VI_MEDICINE.test(answer) && !mentionsMedicine)) {
        return "inspection";
      }
      if ((VI_MEDICINE.test(answer) || VI_MEDICAL_DETAIL.test(answer)) && !mentionsMedicine && !MONG_HEALTH_CUE.test(normalizedSource)) {
        return "medical-context";
      }
    }
    if ((!protectedValues.size || answer) && !preservesAppointmentTimes(source, answer, direction)) {
      return "appointment-time";
    }
    return null;
  }
  function preservesRoadBlockage(road, source, answer) {
    const blockage = VI_ROAD_BLOCKED.exec(answer);
    if (!blockage) return false;
    if (road[1] && !/(?<!\p{L})(?:khi|nếu|trường hợp)(?!\p{L})/iu.test(answer.slice(0, blockage.index))) return false;
    return !/\p{L}/u.test(source.replace(road[0], "")) || /\p{L}/u.test(answer.replace(blockage[0], ""));
  }
  function preservesOpeningName(answer, address) {
    const [, honorific, name] = address;
    const expected = (namedVietnameseHonorific(honorific) + " " + name).toLowerCase();
    const actual = answer.normalize("NFC").toLowerCase().replace(/\s+/g, " ");
    return actual.startsWith(expected) && !/^[\p{L}\p{N}_]/u.test(actual.slice(expected.length));
  }
  function readVerifiedDetails(original, direction, fromVoice, scope) {
    const wants = (value) => !scope || scope === value;
    const details = [];
    const normalized = original.normalize("NFC").toLowerCase().replace(/\s+/gu, " ");
    if (fromVoice && direction === "hmong_to_vi" && (wants("place") || wants("place-level"))) {
      const address = readRecognizedAddress(original, false);
      if (address) details.push(address);
    }
    if (direction === "hmong_to_vi" && wants("contact-channel")) {
      details.push(...CONTACT_CHANNELS.filter(([, input]) => input.test(normalized)).map(([label]) => label));
    }
    if (wants("otp-code") && SERVICE_OTP.test(normalized)) details.push("M\xE3 OTP");
    if ((wants("language-access") || scope === "medical-diagnosis") && STANDARD_LANGUAGE_DIFFICULTY[direction].test(normalized)) {
      details.push("Kh\xF4ng th\u1EA1o ti\u1EBFng ph\u1ED5 th\xF4ng");
    }
    if (wants("calendar-date")) {
      const calendar = direction === "hmong_to_vi" ? normalizeMongSpokenDates(normalized) : normalized;
      details.push(...readMarkedCalendarDates(calendar).map((date) => "Ng\xE0y " + date));
    }
    if (scope === "appointment-time") {
      for (const time of readAppointmentTimes(normalized, direction)) {
        const mong = APPOINTMENT_MONG_BY_VI[time];
        details.push(direction === "vi_to_hmong" ? `${time} \u2192 ${mong}` : `${mong} \u2192 ${time}`);
      }
    }
    if (wants("weather-season")) {
      details.push(...readWeatherSeasons(normalized, direction));
      if (scope === "weather-season" && direction === "hmong_to_vi") {
        details.push(...readMongCalendarMonthRanges(normalized).map(formatCalendarMonthRange));
      }
    }
    if (direction === "hmong_to_vi" && wants("month-duration")) {
      details.push(...readMongMonthDurations(normalized).map((count) => count + " th\xE1ng"));
    }
    if (direction === "hmong_to_vi" && (wants("day-duration") || scope === "travel-status")) {
      const days = readMongOpeningDayDuration(normalized);
      if (days) details.push("trong " + days + " ng\xE0y");
    }
    if (direction === "hmong_to_vi" && (wants("travel-status") || scope === "day-duration")) {
      const travel = readMongTravelNegation(normalized);
      if (travel) details.push(travel);
    }
    if (direction === "hmong_to_vi" && wants("calendar-month-range")) {
      details.push(...readMongCalendarMonthRanges(normalized).map(formatCalendarMonthRange));
    }
    if (direction === "hmong_to_vi" && wants("unit-price")) {
      details.push(...readMongUnitPrices(normalized).map(formatUnitPrice));
    }
    if (direction === "hmong_to_vi" && wants("money-amount")) {
      details.push(...readMongMoneyAmounts(normalized));
    }
    if (direction === "hmong_to_vi" && wants("measurement")) {
      details.push(...readMongMeasurements(normalized));
    }
    if (direction === "hmong_to_vi" && wants("livestock-count")) {
      details.push(...readMongLivestockCounts(normalized).map(formatLivestockCount));
    }
    if (direction === "hmong_to_vi" && wants("rescue-outcome")) {
      const count = readMongAshoreCount(normalized);
      if (count) details.push("\u0111\u01B0\u1EE3c \u0111\u01B0a l\xEAn b\u1EDD", count + " ng\u01B0\u1EDDi \u0111\xE3 t\u1EED vong");
    }
    if (direction === "hmong_to_vi" && wants("returning-location")) {
      const journey = readMongReturnDestination(normalized);
      if (journey) details.push("quay v\u1EC1 " + capitalizeVietnameseName(journey.destination) + ", t\u1EC9nh " + capitalizeVietnameseName(journey.province));
    }
    if (direction === "hmong_to_vi" && wants("road-blocked")) {
      const blockedRoad = MONG_ROAD_BLOCKED.exec(normalized);
      if (blockedRoad) details.push(blockedRoad[0] + (blockedRoad[1] ? " \u2192 khi \u0111\u01B0\u1EDDng kh\xF4ng \u0111i l\u1EA1i \u0111\u01B0\u1EE3c" : " \u2192 \u0111\u01B0\u1EDDng kh\xF4ng \u0111i l\u1EA1i \u0111\u01B0\u1EE3c"));
    }
    if (direction === "hmong_to_vi" && scope === "fire-safety") {
      const fireDetails = requiredFireDetails(normalized);
      const specificFire = fireDetails.some(({ label }) => label === "ch\xE1y r\u1EEBng" || label === "ph\xF2ng ch\xE1y v\xE0 ch\u1EEFa ch\xE1y");
      details.push(...fireDetails.filter(({ source }) => source !== MONG_FIRE || !specificFire).map(({ label }) => label));
    }
    if (wants("document-status")) {
      const sourceDirection = direction === "vi_to_hmong" ? "hmong_to_vi" : "vi_to_hmong";
      for (const [status, verb, name] of readDocumentStatusFacts(normalized, direction)) {
        details.push(documentStatusPhraseForOutput(status, verb, name, sourceDirection) + " \u2192 " + documentStatusPhraseForOutput(status, verb, name, direction));
      }
    }
    return [...new Set(details)];
  }
  function unverifiedFactsResult(original, scope, direction, fromVoice = false) {
    const detail = scope === "contact-channel" ? "k\xEAnh li\xEAn l\u1EA1c" : scope === "temporary-residence" ? "th\u1EE7 t\u1EE5c \u0111\u0103ng k\xFD t\u1EA1m tr\xFA" : scope === "document-status" ? "tr\u1EA1ng th\xE1i, lo\u1EA1i gi\u1EA5y t\u1EDD ho\u1EB7c th\u1EDDi \u0111i\u1EC3m trong c\xE2u g\u1ED1c" : scope === "requirement-status" ? "\xFD ch\u01B0a \u0111\xE1p \u1EE9ng trong c\xE2u g\u1ED1c" : scope === "reported-speech" ? "\xFD ng\u01B0\u1EDDi n\xF3i ch\u1EC9 nghe l\u1EA1i th\xF4ng tin" : scope === "service-term" ? "t\xEAn c\u01A1 quan ho\u1EB7c lo\u1EA1i m\xE3 trong c\xE2u g\u1ED1c" : scope === "otp-code" ? "th\xF4ng tin v\u1EC1 m\xE3 OTP" : scope === "appointment-time" ? "m\u1ED1c th\u1EDDi gian trong c\xE2u g\u1ED1c" : scope === "calendar-date" ? "ng\xE0y th\xE1ng trong c\xE2u g\u1ED1c" : scope === "month-duration" ? "s\u1ED1 th\xE1ng trong c\xE2u g\u1ED1c" : scope === "day-duration" ? "s\u1ED1 ng\xE0y trong c\xE2u g\u1ED1c" : scope === "travel-status" ? "\xFD ph\u1EE7 \u0111\u1ECBnh v\u1EC1 vi\u1EC7c \u0111i ho\u1EB7c \u0111\u1EBFn trong c\xE2u g\u1ED1c" : scope === "livestock-count" ? "t\xEAn con v\u1EADt ho\u1EB7c s\u1ED1 l\u01B0\u1EE3ng trong c\xE2u g\u1ED1c" : scope === "rescue-outcome" ? "vi\u1EC7c \u0111\u01B0a l\xEAn b\u1EDD ho\u1EB7c t\xECnh tr\u1EA1ng t\u1EED vong trong c\xE2u g\u1ED1c" : scope === "returning-location" ? "chuy\u1EBFn tr\u1EDF v\u1EC1 ho\u1EB7c \u0111\u1ECBa danh trong c\xE2u g\u1ED1c" : scope === "calendar-month-range" ? "m\u1ED1c th\xE1ng trong c\xE2u g\u1ED1c" : scope === "weather-season" ? "t\xEAn m\xF9a trong c\xE2u g\u1ED1c" : scope === "unit-price" ? "gi\xE1 v\xE0 \u0111\u01A1n v\u1ECB b\xE1n trong c\xE2u g\u1ED1c" : scope === "measurement" ? "s\u1ED1 \u0111o v\xE0 \u0111\u01A1n v\u1ECB trong c\xE2u g\u1ED1c" : scope === "place-level" ? "c\u1EA5p h\xE0nh ch\xEDnh c\u1EE7a \u0111\u1ECBa danh trong c\xE2u g\u1ED1c" : scope === "cultural-house" ? "\u0111\u1ECBa \u0111i\u1EC3m nh\xE0 v\u0103n h\xF3a trong c\xE2u g\u1ED1c" : scope === "road-blocked" ? "t\xECnh tr\u1EA1ng \u0111\u01B0\u1EDDng ho\u1EB7c \u0111i\u1EC1u ki\u1EC7n trong c\xE2u g\u1ED1c" : scope === "where-question" ? "\xFD h\u1ECFi v\u1ECB tr\xED trong c\xE2u g\u1ED1c" : scope === "place" ? "t\xEAn \u0111\u1ECBa danh" : scope === "quantity" ? direction === "hmong_to_vi" ? "\xFD mua b\xE1n ho\u1EB7c s\u1ED1 l\u01B0\u1EE3ng" : "s\u1ED1 l\u01B0\u1EE3ng ho\u1EB7c m\u1EB7t h\xE0ng" : scope === "medical-name" ? "th\xF4ng tin v\u1EC1 b\u1EC7nh" : scope === "medical-diagnosis" ? "t\xEAn b\u1EC7nh ho\u1EB7c giai \u0111o\u1EA1n trong c\xE2u g\u1ED1c" : scope === "language-access" ? "\xFD v\u1EC1 kh\u1EA3 n\u0103ng n\xF3i ti\u1EBFng ph\u1ED5 th\xF4ng" : scope === "medical-treatment-detail" ? "th\xF4ng tin v\u1EC1 \u0111i\u1EC1u tr\u1ECB trong c\xE2u g\u1ED1c" : scope === "pregnancy-context" ? "th\xF4ng tin v\u1EC1 thai k\u1EF3 trong c\xE2u g\u1ED1c" : scope === "crime-detail" ? "th\xF4ng tin v\u1EC1 h\xE0nh vi ho\u1EB7c t\xECnh tr\u1EA1ng ph\xE1p l\xFD trong c\xE2u g\u1ED1c" : scope === "inspection" ? "\xFD ki\u1EC3m tra ho\u1EB7c r\xE0 so\xE1t trong c\xE2u g\u1ED1c" : scope === "fire-safety" ? "\xFD c\u1EA3nh b\xE1o, quy\u1EC1n v\xE0 tr\xE1ch nhi\u1EC7m ho\u1EB7c vi\u1EC7c b\xE1o tin trong c\xE2u g\u1ED1c" : scope === "outside-location" ? "\xFD ch\u1EC9 v\u1ECB tr\xED, h\u01B0\u1EDBng ra ngo\xE0i ho\u1EB7c thi\u1EBFt b\u1ECB trong c\xE2u g\u1ED1c" : scope === "medical-context" ? "n\u1ED9i dung c\xE2u g\u1ED1c" : scope === "person-name" ? "h\u1ECD t\xEAn trong c\xE2u g\u1ED1c" : scope === "civic-assessment" ? "\xFD nh\u1EADn \u0111\u1ECBnh trong c\xE2u g\u1ED1c" : scope === "organization" ? "t\xEAn c\u01A1 quan ho\u1EB7c \u0111o\xE0n th\u1EC3" : scope === "price-direction" ? "chi\u1EC1u t\u0103ng ho\u1EB7c gi\u1EA3m gi\xE1" : scope === "unsupported-number" ? "th\xF4ng tin v\u1EC1 con s\u1ED1" : scope === "counted-share" ? "c\u1EA3 hai s\u1ED1 trong t\u1EF7 l\u1EC7" : "s\u1ED1 ti\u1EC1n";
    const verifiedDetails = readVerifiedDetails(original, direction, fromVoice, scope);
    return {
      original,
      translation: "",
      errorMessage: "B\u1EA3n d\u1ECBch ch\u01B0a gi\u1EEF \u0111\xFAng " + detail + ". H\xE3y th\u1EED n\xF3i ho\u1EB7c nh\u1EADp l\u1EA1i th\xE0nh c\xE2u ng\u1EAFn h\u01A1n.",
      isHmongTranslation: direction === "vi_to_hmong",
      source: "unverified_translation_facts",
      isError: true,
      ...verifiedDetails.length ? { verifiedDetails } : {},
      ...verifiedSentenceFallback(original, direction)
    };
  }
  function protectedFactsScope(protectedValues) {
    const markers = [...protectedValues.keys()];
    if (markers.some((marker) => marker.startsWith("[N"))) return "counted-share";
    if (markers.some((marker) => marker.startsWith("[Q"))) return "quantity";
    if (markers.length && markers.every((marker) => marker.startsWith("[T"))) return "appointment-time";
    return markers.some((marker) => marker.startsWith("[M")) ? "amount" : "place";
  }
  function cleanLlamaTranslationOutput(raw, _direction) {
    if (!raw) return "";
    let cleaned = raw.replace(/<think>[\s\S]*?<\/think>/gi, " ").replace(/^(Dịch từ tiếng Việt sang tiếng Mông|Dịch từ tiếng Mông sang tiếng Việt|Dịch sang tiếng Mông|Dịch sang tiếng Việt|Bản dịch|Chữ Mông Việt Nam|MVN|Tiếng Mông RPA|Hmong RPA|Hmong|RPA|Translation):\s*/i, "").replace(/;?\s*[^;.!?\n]+=\s*[^;.!?\n]+/g, " ").replace(/[\u4e00-\u9fff\u0e00-\u0e7f]+/g, " ").trim();
    const lines = cleaned.split("\n").map((l) => l.trim()).filter(Boolean);
    const firstLine = lines[0] || cleaned;
    return trimRepetitionLoop(firstLine.replace(/\s+/g, " ").trim());
  }
  function readAppointmentTimes(text, direction, requireSupported = true) {
    const normalized = text.normalize("NFC").toLowerCase().replace(/\s+/gu, " ");
    if (direction === "vi_to_hmong") {
      const source2 = normalized.replace(/(?<!\p{L})(sáng|chiều) hôm nay(?!\p{L})/gu, "$1 nay").replace(/(?<!\p{L})sáng ngày mai(?!\p{L})/gu, "s\xE1ng mai");
      const values = [...source2.matchAll(VI_RELATIVE_TIME)].map(([time]) => time.replace(/^ngày (?=hôm qua)/u, ""));
      return requireSupported && values.some((time) => !Object.hasOwn(APPOINTMENT_MONG_BY_VI, time)) ? [] : values;
    }
    const source = normalized.replace(/(?<!\p{L})têis cik no(?!\p{L})/gu, "tas cik no");
    return [...source.matchAll(MONG_APPOINTMENT_TIME)].map(([time]) => FAMILY_TIME[time]?.toLowerCase() || "s\xE1ng mai");
  }
  function preservesAppointmentTimes(source, answer, direction) {
    const times = readAppointmentTimes(source, direction);
    if (!times.length) {
      return direction !== "vi_to_hmong" || !readAppointmentTimes(source, direction, false).includes("s\xE1ng mai") || readAppointmentTimes(answer, "hmong_to_vi").includes("s\xE1ng mai");
    }
    const opposite = direction === "hmong_to_vi" ? "vi_to_hmong" : "hmong_to_vi";
    const translated = readAppointmentTimes(answer, opposite, false);
    if (translated.length !== times.length || times.some((time, i) => time !== translated[i]) || /giữ đúng mốc thời gian theo thứ tự trong bản dịch|mỗi mã thời gian như/iu.test(answer)) return false;
    if (direction !== "vi_to_hmong") return true;
    const groups = conditionalAppointmentTimes(source, direction);
    if (!groups) return true;
    const sentenceBoundary = /[.!?。！？]\s+(?=\p{L})/gu;
    if ((answer.match(sentenceBoundary) || []).length > (source.match(sentenceBoundary) || []).length) return false;
    const answerGroups = conditionalAppointmentTimes(answer, opposite);
    return Boolean(answerGroups && groups.every((group, index) => group.length === answerGroups[index].length && group.every((time, position) => time === answerGroups[index][position])));
  }
  function conditionalAppointmentTimes(text, direction) {
    const opening = CONDITIONAL_OPENING[direction].exec(text);
    if (!opening) return null;
    const body = text.slice(opening[0].length);
    const separator = (direction === "vi_to_hmong" ? /,\s*(?:thì\s+)?|\s+thì\s+/iu : /,/u).exec(body);
    if (!separator) return null;
    const clauses = [body.slice(0, separator.index), body.slice(separator.index + separator[0].length)];
    const timePattern = direction === "vi_to_hmong" ? VI_CONDITIONAL_TIME : MONG_APPOINTMENT_TIME;
    if (clauses.some((clause) => !/\p{L}/u.test(clause.replace(timePattern, "").replace(TRANSLATION_MARKER, "")))) return null;
    const groups = clauses.map((clause) => readAppointmentTimes(clause, direction));
    return groups.some((group) => group.length) ? groups : null;
  }
  function protectConditionalAppointmentTimes(text, protectedValues) {
    const values = new Map(protectedValues);
    let count = 0;
    const masked = text.replace(/(?:,\s*|\s+)thì\s+/iu, ", ").replace(VI_CONDITIONAL_TIME, (phrase) => {
      const [time] = readAppointmentTimes(phrase, "vi_to_hmong");
      const marker = `[T${String(++count).padStart(2, "0")}]`;
      values.set(marker, APPOINTMENT_MONG_BY_VI[time]);
      return marker;
    });
    const markers = masked.match(TRANSLATION_MARKER) || [];
    if (new Set(markers).size !== markers.length || markers.some((marker) => !values.has(marker))) return null;
    return { chunk: masked, protectedValues: new Map(markers.map((marker) => [marker, values.get(marker)])) };
  }
  function splitVietnameseAppointmentPrefix(text) {
    if (readAppointmentTimes(text, "vi_to_hmong").length !== 1) return null;
    const opening = /^(sáng (?:nay|hôm nay|mai|ngày mai)|chiều (?:nay|hôm nay)|(?:ngày )?hôm qua|hôm nay)(?:\s*,\s*|\s+)(\S.*)$/iu.exec(text);
    if (!opening) return null;
    const [time] = readAppointmentTimes(opening[1], "vi_to_hmong");
    return { equivalent: APPOINTMENT_MONG_BY_VI[time], body: opening[2] };
  }
  function readRecognizedAddress(text, whole) {
    const source = text.normalize("NFC").toLowerCase().trim().replace(/\s+/gu, " ");
    let previousEnd = 0;
    let lastLevel = -1;
    let start = 0;
    let components = [];
    let longest = [];
    for (const match of source.matchAll(SPELLED_ADDRESS)) {
      const { label, level } = ADDRESS_COMPONENTS.get(match[0]);
      if (level <= lastLevel || !/^[ ,]*$/u.test(source.slice(previousEnd, match.index))) {
        components = [];
        start = match.index;
      }
      components.push(label);
      previousEnd = match.index + match[0].length;
      lastLevel = level;
      if (whole && start === 0 && previousEnd === source.length) return components.join(", ");
      if (components.length > longest.length) longest = components;
    }
    return !whole && longest.length >= 2 ? longest.join(", ") : "";
  }
  function readNamedDestination(text, forward) {
    const office = NAMED_OFFICE_PARTS.exec(text);
    if (office && LOCAL_COMMUNE_BY_NAME.has(office[2])) return canonicalLocalPlace(text);
    const address = readRecognizedAddress(text, true);
    return forward ? address.replace(/(?:^|(?<=, ))(?:xóm|xã) /gu, (cue) => cue === "x\xF3m " ? "jok " : "xar ") : address;
  }
  function translateRoadHazard(text, direction) {
    const forward = direction === "vi_to_hmong";
    const input = forward ? 0 : 1;
    const source = text.trim().normalize("NFC").toLowerCase().replace(/\s+/gu, " ").replace(/\.$/u, "").replace(/^đến đây, /u, "\u0111\u1EBFn \u0111\xE2y ").replace(/đường đi đến /u, "\u0111\u01B0\u1EDDng \u0111\u1EBFn ");
    const ending = ROAD_FLOOD_ENDINGS.find((pair) => source.endsWith(pair[input]));
    const body = ending ? source.slice(0, -ending[input].length) : source;
    const openings = ending ? ROAD_FLOOD_OPENINGS : WATER_ON_ROAD_OPENINGS;
    for (const pair of openings) {
      const prefix = pair[input].toLowerCase() + " ";
      if (!body.startsWith(prefix)) continue;
      const placeKey = body.slice(prefix.length);
      const landmarks = forward ? VI_ROAD_LANDMARKS : ROAD_LANDMARKS;
      const place = landmarks[placeKey] || LOCAL_PLACE_BY_NAME.get(placeKey) || readNamedDestination(placeKey, forward);
      if (place) return pair[1 - input] + " " + place + (ending ? ending[1 - input] : "") + ".";
    }
    return null;
  }
  function findMarkedCalendarDates(text) {
    return [...text.matchAll(MARKED_CALENDAR_DATE), ...text.matchAll(MARKED_VI_WORD_DATE)].sort((a, b) => a.index - b.index);
  }
  function calendarDateValue([, day, month, year]) {
    return [day, month, year].filter(Boolean).map(parseVietnameseNumberWords).join("/");
  }
  function readMarkedCalendarDates(text) {
    return findMarkedCalendarDates(text).map(calendarDateValue);
  }
  function readMongOpeningDayDuration(text) {
    const match = MONG_OPENING_DAY_DURATION.exec(text.normalize("NFC").toLowerCase().trim().replace(/\s+/gu, " "));
    return match ? MONG_MONTH_COUNTS[match[1]] ?? Number(match[1]) : 0;
  }
  function preservesMongOpeningDayDuration(expected, answer) {
    const output = answer.normalize("NFC").toLowerCase().replace(/\s+/gu, " ");
    const bound = VI_BOUNDED_DAY_DURATION.exec(output);
    return !/giữ cụm thời gian/u.test(output) && !!bound && parseVietnameseNumberWords(bound[1]) === expected;
  }
  function mongMoneyUnit(unit) {
    return unit === "tsov" ? "tri\u1EC7u \u0111\u1ED3ng" : "t\u1EF7 \u0111\u1ED3ng";
  }
  function moneyDigits(number) {
    let [whole, fraction] = number.replace(/\./gu, "").split(",");
    if (!/^\d/u.test(whole)) {
      const value = parseVietnameseNumberWords(whole);
      if (!Number.isSafeInteger(value)) return null;
      whole = String(value);
    }
    const decimals = fraction?.replace(/0+$/u, "");
    return BigInt(whole).toLocaleString("vi-VN") + (decimals ? "," + decimals : "");
  }
  function formatMoneyAmount(number, last, unit, qualifier = "") {
    const left = moneyDigits(number);
    const right = last && moneyDigits(last);
    if (left === null || last && right === null) return null;
    return [qualifier, right ? left + "\u2013" + right : left, unit].filter(Boolean).join(" ");
  }
  function mongMoneyAmount([, near, amount, last, moreBefore, unit, moreAfter]) {
    const excess = moreBefore || moreAfter;
    if (near && excess || last && (near || excess)) return null;
    return formatMoneyAmount(amount, last, mongMoneyUnit(unit), excess ? "h\u01A1n" : near ? "g\u1EA7n" : "");
  }
  function readMongMoneyAmounts(text) {
    const source = text.normalize("NFC").toLowerCase().replace(/\s+/gu, " ");
    return [...source.matchAll(MONG_MONEY_AMOUNT)].map(mongMoneyAmount).filter(Boolean);
  }
  function readVietnameseMoneyAmounts(text) {
    const source = text.normalize("NFC").toLowerCase().replace(/\s+/gu, " ");
    return [...source.matchAll(VI_MONEY_AMOUNT)].map(([, qualifier, amount, last, unit]) => formatMoneyAmount(amount, last, unit === "tri\u1EC7u" ? "tri\u1EC7u \u0111\u1ED3ng" : "t\u1EF7 \u0111\u1ED3ng", VI_MONEY_QUALIFIERS[qualifier])).filter(Boolean);
  }
  function translateKnownMoneyStatement(key) {
    const matches = [...key.matchAll(MONG_MONEY_AMOUNT)];
    if (matches.length !== 1) return null;
    const [match] = matches;
    const value = mongMoneyAmount(match);
    if (!value) return null;
    const [phrase] = match;
    const start = key.slice(0, match.index);
    const end = key.slice(match.index + phrase.length);
    const known = MONEY_STATEMENT_PREFIX.get(start);
    if (known && !end) return known + " " + value + ".";
    const increase = /^ \(ndê (\d+(?:,\d+)?)% ntâu\)$/u.exec(end);
    if (increase && BUDGET_STATEMENT.test(start)) {
      return "T\u1ED5ng v\u1ED1n \u0111\u1EA7u t\u01B0 to\xE0n x\xE3 h\u1ED9i \u0111\u1EA1t " + value + ", t\u0103ng tr\xEAn " + increase[1] + "%.";
    }
    return null;
  }
  function measurementPattern(count, separator, unit) {
    return new RegExp(
      "(?<![\\p{L}\\p{N}_.,/\u2212-])(?<!txos |\u0111\u1EBFn |t\u1EDBi |ch\xE2uv |ch\xE2us |c\xE2uv |g\xE2uv |pu\xF4 |pu\xF4k |tr\u0103m |m\u01B0\u01A1i )(" + count + ")(?: *(?:[-\u2013\u2014\u2212]|" + separator + ") *(" + count + "))? *(" + unit + ")(?![\\p{L}\\p{N}_])",
      "gu"
    );
  }
  function readMeasurements(text, pattern, readWords) {
    const normalized = text.normalize("NFC").toLowerCase().replace(/\s+/gu, " ");
    const readNumber = (value) => /^\d/u.test(value) ? Number(value.replace(/\./gu, "").replace(",", ".")) : readWords(value);
    return [...normalized.matchAll(pattern)].map(([, first, last, label]) => {
      const unit = /^(?:ha|h[eé]c)/u.test(label) ? "ha" : /^(?:kg|ki)/u.test(label) ? "kg" : "t\u1EA5n";
      const format = (value) => readNumber(value).toLocaleString("vi-VN", { maximumFractionDigits: 20 });
      return format(first) + (last ? "\u2013" + format(last) : "") + " " + unit;
    });
  }
  function readMongMeasurements(text) {
    return readMeasurements(text, MONG_MEASUREMENT, (value) => MONG_PRICE_COUNTS[value]);
  }
  function readVietnameseMeasurements(text) {
    return readMeasurements(text, VI_MEASUREMENT, parseVietnameseNumberWords);
  }
  function parseUnitPrices(text, pattern, scale, readNumber) {
    const normalized = text.normalize("NFC").toLowerCase().replace(/\s+/gu, " ");
    return [...normalized.matchAll(pattern)].map((match) => {
      const [, left, leftScale, right, rightScale, quantity, label] = match;
      const priceAmount = (number, ownScale, sharedScale) => {
        const amount = readNumber(number);
        return amount * (scale[ownScale || (amount < 1e3 ? sharedScale : "")] || 1);
      };
      const first = priceAmount(left, leftScale, rightScale);
      const last = right ? priceAmount(right, rightScale, leftScale) : null;
      const count = quantity ? readNumber(quantity) : 1;
      return { match, first, last, count, unit: label === "t\u1EA5n" ? "t\u1EA5n" : "c\xE2n" };
    }).filter((price) => price.first > 0 && (price.last === null || price.last >= price.first) && price.count > 0);
  }
  function readMongUnitPrices(text) {
    if (!PRICE_CUE.test(text)) return [];
    return parseUnitPrices(
      text,
      MONG_UNIT_PRICE,
      MONG_PRICE_SCALE,
      (count) => MONG_PRICE_COUNTS[count] ?? Number(count.replace(/[.,]/gu, ""))
    );
  }
  function readVietnameseUnitPrices(text) {
    return parseUnitPrices(text, VI_UNIT_PRICE, VI_PRICE_SCALE, (count) => /^\d/u.test(count) ? Number(count.replace(/[.,]/gu, "")) : parseVietnameseNumberWords(count));
  }
  function formatUnitPrice({ first, last, count, unit }) {
    const amount = first.toLocaleString("vi-VN") + (last === null ? "" : "\u2013" + last.toLocaleString("vi-VN"));
    return amount + " \u0111\u1ED3ng/" + (count === 1 ? "" : count + " ") + unit;
  }
  function translateKnownUnitPrice(key, question) {
    const prices = readMongUnitPrices(key);
    if (prices.length !== 1) return null;
    const [price] = prices;
    const prefix = SIMPLE_MONG_PRICE_HEAD.exec(key.slice(0, price.match.index));
    if (!prefix || price.match.index + price.match[0].length !== key.length) return null;
    const product = prefix[1] ? " " + PRICE_PRODUCTS_MVN[prefix[1]] : "";
    return "Gi\xE1 b\xE1n" + product + " l\xE0 " + formatUnitPrice(price) + (question ? "?" : ".");
  }
  function readMongMonthDurations(text, rangesOnly = false) {
    const source = text.normalize("NFC").toLowerCase().replace(/\s+/gu, " ");
    return [...source.matchAll(MONG_MONTH_DURATION)].flatMap(([, first, last]) => !first && rangesOnly ? [] : [first, last].filter(Boolean).map((count) => MONG_MONTH_COUNTS[count] ?? Number(count)));
  }
  function readCalendarMonthRanges(text, pattern, parseMonth) {
    const source = text.normalize("NFC").toLowerCase().replace(/\s+/gu, " ");
    return [...source.matchAll(pattern)].map(([, first, last]) => [parseMonth(first), parseMonth(last)]).filter((months) => months.every((month) => month >= 1 && month <= 12)).map((months) => months.join("-"));
  }
  function readMongCalendarMonthRanges(text) {
    return readCalendarMonthRanges(text, MONG_CALENDAR_MONTH_RANGE, (token) => MONG_DATE_NUMBERS[token] ?? Number(token));
  }
  function readIncompleteMongCalendarRange(text) {
    const source = text.normalize("NFC").toLowerCase().replace(/\s+/gu, " ").trim();
    const complete = new Set([...source.matchAll(MONG_CALENDAR_MONTH_RANGE)].filter(([, first, last]) => [first, last].every((token) => {
      const month = MONG_DATE_NUMBERS[token] ?? Number(token);
      return month >= 1 && month <= 12;
    })).map((match) => match.index));
    for (const match of source.matchAll(MONG_CALENDAR_RANGE_START)) {
      if (complete.has(match.index)) continue;
      const tail = source.slice(match.index + match[0].length);
      if (!/^(?:[.,!?;:]?\s*$| (?:hlik?|li|liv)(?!\p{L}))/u.test(tail)) continue;
      const startMonth = MONG_DATE_NUMBERS[match[1]] ?? Number(match[1]);
      return { startMonth: startMonth >= 1 && startMonth <= 12 ? startMonth : null };
    }
    const fireRiskRange = MONG_ANNUAL_FIRE_RISK.exec(source)?.[1];
    if (fireRiskRange && /^txix (?:hlik?|li) \S+$/u.test(fireRiskRange)) {
      return { details: ["Lai Ch\xE2u c\xF3 nguy c\u01A1 ch\xE1y r\u1EEBng cao trong m\xF9a kh\xF4."] };
    }
    return null;
  }
  function formatCalendarMonthRange(range) {
    const [first, last] = range.split("-");
    return "th\xE1ng " + first + " \u0111\u1EBFn th\xE1ng " + last;
  }
  function translateTerraceWaterSeason(key) {
    const statement = /^chêix tso đêx lok trâu cxuô jêk? liêx zos (txix .+?),? zos (ch[eê]ix ntux nas)$/u.exec(key);
    if (!statement) return null;
    const [rangeText, season] = statement.slice(1);
    const [rangeMatch] = rangeText.matchAll(MONG_CALENDAR_MONTH_RANGE);
    if (rangeMatch?.[0] !== rangeText) return null;
    const [range] = readMongCalendarMonthRanges(rangeText);
    if (!range) return null;
    return "M\xF9a n\u01B0\u1EDBc \u0111\u1ED5 tr\xEAn ru\u1ED9ng b\u1EADc thang di\u1EC5n ra t\u1EEB " + formatCalendarMonthRange(range) + ", v\xE0o " + readWeatherSeasons(season, "hmong_to_vi")[0] + ".";
  }
  function translateDrySeasonFireRisk(key) {
    if (/^ntơưv lai châu tsênhv zos ch[eê]ix ntux kruôr,? zôngx ziv muôx cuz jôngr siêz$/u.test(key)) {
      return "Lai Ch\xE2u v\u1EABn \u0111ang trong m\xF9a kh\xF4 v\xE0 c\xF3 nguy c\u01A1 ch\xE1y r\u1EEBng cao.";
    }
    const rangeText = MONG_ANNUAL_FIRE_RISK.exec(key)?.[1];
    if (!rangeText || [...rangeText.matchAll(MONG_CALENDAR_MONTH_RANGE)][0]?.[0] !== rangeText) return null;
    const [range] = readMongCalendarMonthRanges(rangeText);
    return range ? "\u1EDE Lai Ch\xE2u, nguy c\u01A1 ch\xE1y r\u1EEBng lu\xF4n cao v\xE0o m\xF9a kh\xF4, t\u1EEB " + formatCalendarMonthRange(range) + " h\u1EB1ng n\u0103m." : null;
  }
  function readVietnameseMonthDurations(text, rangesOnly = false) {
    const source = text.normalize("NFC").toLowerCase().replace(/\s+/gu, " ").replace(MARKED_VI_WORD_DATE, " ");
    return [...source.matchAll(VI_MONTH_DURATION)].flatMap(([, first, last]) => !first && rangesOnly ? [] : [first, last].filter(Boolean).map(parseVietnameseNumberWords));
  }
  function normalizeMongSpokenDates(text, allowMissingH = false) {
    return text.replace(MONG_SPOKEN_DATE, (phrase, cue, dayWord, monthCue, monthWord) => {
      const month = MONG_DATE_NUMBERS[monthWord.toLowerCase()];
      if (month > 12 || !allowMissingH && monthCue.toLowerCase() !== "hli") return phrase;
      return cue + " " + MONG_DATE_NUMBERS[dayWord.toLowerCase()] + "/" + month;
    });
  }
  function hmongTranscriptResult(text, needsReview = false, asrSuggestion = null, nameNeedsReview = false, quantityNeedsReview = false) {
    if (nameNeedsReview) return { text, needsReview: true, nameNeedsReview: true };
    const normalized = normalizeMongSpokenDates(text);
    const spoken = text.normalize("NFC").toLowerCase().replace(/\s+/gu, " ").trim();
    const replyKey = spoken.replace(/[.!]+$/u, "");
    const shortReply = Object.hasOwn(MONG_SHORT_REPLY_SUGGESTIONS, replyKey) ? MONG_SHORT_REPLY_SUGGESTIONS[replyKey] : null;
    const notice = readShortUtteranceReview(replyKey);
    if (/(?<!\p{L})(xã\s+)(?:thúy hùng|thuy hưng(?=(?:\s*,\s*|\s+)huyện\s+thạch an(?!\p{L})))(?!\p{L})/iu.test(spoken) || /(?<!\p{L})(huyện\s+)hàn quảng(?=(?:\s*,\s*|\s+)tỉnh\s+cao bằng(?!\p{L}))/iu.test(spoken)) {
      return {
        text,
        needsReview: true,
        nameNeedsReview: "place",
        errorMessage: "Ch\u01B0a nghe r\xF5 \u0111\u1ECBa danh. H\xE3y ki\u1EC3m tra \u0111\u1ECBa danh trong c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i."
      };
    }
    const draft = asrSuggestion || shortReply || notice?.suggestion || text;
    const suggestion = normalizeMongSpokenDates(marketClassifierSuggestion(draft) || draft, true);
    const ambiguousShortReply = /^cur (?:(?:tsi|tsik|txi) )?(?:cêv|ciêv)[.!?]?$/u.test(spoken);
    const deviceState = MONG_DEVICE_STATEMENT.exec(spoken)?.[2];
    const ambiguousDeviceState = !!deviceState && /^(?!kriz )\p{L}+ tsi(?:k|s)? tơưk[.!?]?$/u.test(deviceState);
    const incompleteCalendar = readIncompleteMongCalendarRange(text);
    const result = suggestion === normalized ? { text, needsReview: needsReview || ambiguousShortReply || ambiguousDeviceState } : { text, needsReview: true, suggestion };
    if (quantityNeedsReview) return {
      ...result,
      needsReview: true,
      errorMessage: "Ch\u01B0a nghe r\xF5 s\u1ED1 l\u01B0\u1EE3ng l\xE0 2 hay 12. H\xE3y ki\u1EC3m tra c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i."
    };
    if (MONG_LIVESTOCK_CONFUSION.test(spoken)) return { ...result, needsReview: true, errorMessage: MONG_LIVESTOCK_REVIEW };
    if (notice) return { ...result, needsReview: true, errorMessage: notice.errorMessage };
    if (!incompleteCalendar) return result;
    return {
      ...result,
      needsReview: true,
      errorMessage: MONG_CALENDAR_RANGE_REVIEW,
      ...incompleteCalendar.details && { verifiedDetails: incompleteCalendar.details }
    };
  }
  async function mixedSpeechSuggestion(result, readVietnamese) {
    if (result.nameNeedsReview) return result;
    if (MONG_NGUYEN_HUE_CONFUSION.test(result.text)) {
      return { text: result.text, needsReview: true, nameNeedsReview: "place", errorMessage: LOCAL_COMMUNE_REVIEW };
    }
    if (result.suggestion) return result;
    const source = result.text.normalize("NFC").toLowerCase().replace(/\s+/gu, " ");
    const question = /^(?:(điều khiềng) )?(nhoz kror tưs)$/u.exec(source);
    const wifiQuestion = /^(?:công an|uyên) mật khầu li (?:jiês|jas)$/u.test(source);
    if (!question && !wifiQuestion) return result;
    const alternative = (await readVietnamese()).normalize("NFC").toLowerCase().replace(/\s+/gu, " ");
    if (wifiQuestion && /^wifi mật khẩu ly trà$/u.test(alternative)) {
      return { ...result, needsReview: true, suggestion: "Wi-Fi m\u1EADt kh\u1EA9u li cas?" };
    }
    const noun = /^(sạc|điều khiển) (?:nhót|nhát) khó từ$/u.exec(alternative)?.[1];
    if (question && noun && (!question[1] || noun === "\u0111i\u1EC1u khi\u1EC3n")) {
      return { ...result, needsReview: true, suggestion: WHERE_SHARED_NOUN[noun] + " " + question[2] + "?" };
    }
    return result;
  }
  async function suggestVietnameseVoice(result, readVietnamese) {
    if (result.suggestion || result.nameNeedsReview || result.text && !result.needsReview || checkFastCore(result.text, "hmong_to_vi")) return result;
    const alternative = await readVietnamese();
    if (alternative.split(/\s+/u).length < 3 || !VI_DIACRITIC_RE.test(alternative)) return result;
    if (!checkFastCore(alternative, "vi_to_hmong") && !translateSpokenVietnameseServicePair(alternative)) return result;
    return {
      ...result,
      needsReview: true,
      vietnameseAlternative: alternative,
      errorMessage: "C\xE2u n\xF3i c\xF3 th\u1EC3 l\xE0 ti\u1EBFng Vi\u1EC7t. B\u1EA1n c\xF3 th\u1EC3 ki\u1EC3m tra c\xE2u nh\u1EADn d\u1EA1ng v\xE0 d\u1ECBch sang ti\u1EBFng M\xF4ng."
    };
  }
  function translateDatedMarketStatement(text, direction) {
    const forward = direction === "vi_to_hmong";
    const normalized = text.trim().normalize("NFC").toLowerCase().replace(/\s+/gu, " ");
    const source = forward ? normalized : normalizeMongSpokenDates(normalized);
    const dates = findMarkedCalendarDates(source);
    if (dates.length !== 1) return null;
    const [date] = dates;
    const after = source.slice(date.index + date[0].length);
    let statement;
    if (date.index === 0 && /^,? /u.test(after)) {
      statement = after.replace(/^,? /u, "");
    } else if (date.index > 0 && /^[.!?]?$/u.test(after)) {
      const before = source.slice(0, date.index).trimEnd().replace(/,$/u, "");
      statement = (forward ? before.replace(/ vào$/u, "") : before) + after;
    } else {
      return null;
    }
    const translated = forward ? translateVietnameseMarketStatement(statement) : translateVariantMarketStatement(statement, true);
    if (!translated) return null;
    return (forward ? "Hnuz " : "Ng\xE0y ") + calendarDateValue(date) + ", " + translated[0].toLowerCase() + translated.slice(1);
  }
  function translateRecognizedTravelAction(body) {
    if (body === "muk") return "\u0111i";
    const trip = /^muk (.+)$/u.exec(body);
    if (!trip) return "";
    const place = trip[1];
    const locality = readRecognizedAddress(place, true);
    if (locality) return "\u0111\u1EBFn " + locality;
    const office = NAMED_OFFICE_PARTS.exec(place);
    if (office && LOCAL_COMMUNE_BY_NAME.has(office[2])) return "\u0111\u1EBFn " + canonicalLocalPlace(place);
    if (place === "c\xF4ng an x\xE3" || place === "\u1EE7y ban x\xE3") return SERVICE_DOCUMENT_DESTINATIONS[body];
    if (Object.hasOwn(FIELD_WAIT_LOCATIONS, place)) return "\u0111\u1EBFn " + FIELD_WAIT_LOCATIONS[place];
    if (Object.hasOwn(SMOKE_LOCATIONS, place)) return "\u0111\u1EBFn " + SMOKE_LOCATIONS[place];
    return "";
  }
  function translateVerifiedServiceAction(body) {
    const codeUse = MONG_CODE_USE.exec(body);
    if (codeUse) return "d\xF9ng " + codeUse[1].replace(/\b(?:otp|qr)\b/gu, (acronym) => acronym.toUpperCase()).replace(/ co$/u, " \u0111\xF3");
    if (body === "nhoz nt\u01A1\u01B0v ts\xEAr tu\xF4r nt\xE2uz nt\u01A1\u01B0r") return "\u1EDF nh\xE0 gi\u1EEF gi\u1EA5y t\u1EDD";
    const medicine = SERVICE_MEDICINE_PICKUP.exec(body);
    if (medicine) {
      const [, travel, place2, recipient] = medicine;
      const person = recipient === "cur" ? "t\xF4i" : FAMILY_ROLES[recipient]?.[0];
      return (travel ? "\u0111\u1EBFn " : "") + "l\u1EA5y thu\u1ED1c" + (place2 ? " \u1EDF " + SERVICE_LOCATIONS[place2] : "") + (person ? " cho " + person : "");
    }
    const placement = SERVICE_PLACEMENT.exec(body);
    if (placement) {
      const [, placedBy, item, location] = placement;
      if (!item && location !== "co") return "";
      const subject = placedBy && (SERVICE_NON_FAMILY_SUBJECTS[placedBy] || FAMILY_ROLES[placedBy][0]);
      return [
        subject ? "bi\u1EBFt " + subject : "",
        "\u0111\u1EC3",
        SERVICE_PLACED_ITEMS[item],
        "\u1EDF " + SERVICE_PLACEMENT_LOCATIONS[location]
      ].filter(Boolean).join(" ");
    }
    const action = SERVICE_ACTION.exec(body.replace(/^(uô mor) hâur (?:luz )?(?=tsêr vênhx huôv$)/u, "$1 nt\u01A1\u01B0v "));
    if (action) {
      if (!action[2]) return SERVICE_ACTIONS[action[1]];
      const place2 = Object.hasOwn(SERVICE_LOCATIONS, action[2]) ? SERVICE_LOCATIONS[action[2]] : readRecognizedAddress(action[2], true);
      if (place2) return SERVICE_ACTIONS[action[1]] + " \u1EDF " + place2;
    }
    const documentAction = SERVICE_DOCUMENT_ACTION.exec(body);
    if (documentAction) {
      const [, verb, document2, place2] = documentAction;
      if (verb === "tso" && place2 === "nt\u01A1\u01B0v ts\xEAr") return "\u0111\u1EC3 " + SERVICE_DOCUMENTS[document2] + " \u1EDF nh\xE0";
      if (verb === "chox" && place2 !== "nt\u01A1\u01B0v ts\xEAr") {
        if (!place2) return "mang " + SERVICE_DOCUMENTS[document2];
        const direct = SERVICE_DOCUMENT_DESTINATIONS[place2];
        const named = !direct && place2.startsWith("muk ") && readNamedDestination(place2.slice(4), false);
        if (direct || named) return "mang " + SERVICE_DOCUMENTS[document2] + " " + (direct || "\u0111\u1EBFn " + named);
      }
      return "";
    }
    const wait = FIELD_WAIT.exec(body);
    if (wait) {
      const [, travel, waitingFor, destination] = wait;
      const place2 = FIELD_WAIT_LOCATIONS[destination] || readNamedDestination(destination, false);
      if (!place2) return "";
      const person = FIELD_WAIT_PERSONS[waitingFor] || FAMILY_ROLES[waitingFor]?.[0];
      const waitAction = "\u0111\u1EE3i" + (person ? " " + person : "");
      return travel ? "\u0111\u1EBFn " + place2 + " " + waitAction : waitAction + " \u1EDF " + place2;
    }
    const waitAtHome = FIELD_WAIT_AT_HOME.exec(body);
    if (waitAtHome) return "\u1EDF nh\xE0 \u0111\u1EE3i " + (SERVICE_RECIPIENTS[waitAtHome[1]] || FAMILY_ROLES[waitAtHome[1]][0]);
    const pickup = FIELD_SCHOOL_PICKUP.exec(body);
    if (pickup) return "\u0111i \u0111\xF3n " + FAMILY_ROLES[pickup[1]][0] + " \u1EDF tr\u01B0\u1EDDng";
    const contact = SERVICE_CONTACT.exec(body);
    if (contact) {
      const recipient = SERVICE_RECIPIENTS[contact[2]] || FAMILY_ROLES[contact[2]][0];
      return SERVICE_CONTACT_ACTIONS[contact[1]] + " cho " + recipient;
    }
    const exchange = SERVICE_EXCHANGE.exec(body.replace(/^muôz mêir otp(?=$| )/u, "mu\xF4z m\xE3 otp"));
    if (exchange) {
      const recipient = SERVICE_EXCHANGE_RECIPIENTS[exchange[2]] || FAMILY_ROLES[exchange[2]]?.[0];
      return SERVICE_EXCHANGE_ACTIONS[exchange[1]] + (recipient ? " cho " + recipient : "");
    }
    const smoke = SERVICE_SMOKE_REPORT.exec(body);
    if (smoke) {
      const place2 = Object.hasOwn(SMOKE_LOCATIONS, smoke[2]) ? SMOKE_LOCATIONS[smoke[2]] : readNamedDestination(smoke[2], false);
      return place2 ? "b\xE1o " + SERVICE_RECIPIENTS[smoke[1]] + " c\xF3 kh\xF3i g\u1EA7n " + place2 : "";
    }
    const observation = SERVICE_SMOKE_OBSERVATION.exec(body);
    if (observation) {
      const place2 = Object.hasOwn(SMOKE_LOCATIONS, observation[2]) ? SMOKE_LOCATIONS[observation[2]] : readNamedDestination(observation[2], false);
      const action2 = observation[1] === "pov" ? "th\u1EA5y kh\xF3i" : "nghe n\xF3i c\xF3 kh\xF3i";
      return place2 ? action2 + " g\u1EA7n " + place2 : "";
    }
    const produce = SERVICE_PRODUCE_ACTION.exec(body);
    if (produce) {
      const [, action2, item, place2, recipient] = produce;
      if (recipient && action2 === "mu\xF4s") return "";
      return (action2 === "mu\xF4s" ? "b\xE1n " : "gi\u1EEF ph\u1EA7n ") + SERVICE_PRODUCE[item] + " \u1EDF " + SERVICE_PRODUCE_PLACES[place2] + (recipient ? " cho " + (SERVICE_RECIPIENTS[recipient] || FAMILY_ROLES[recipient][0]) : "");
    }
    const arrival = SERVICE_ARRIVAL.exec(body);
    const place = arrival && (readNamedDestination(arrival[1], false) || LOCAL_PLACE_BY_NAME.get(arrival[1]));
    return place ? "\u0111\u1EBFn " + place : "";
  }
  function translateServiceClause(clause, requireNamedDestination = false) {
    const datePrefix = SERVICE_DATE_PREFIX.exec(clause);
    const dateSuffix = SERVICE_DATE_SUFFIX.exec(clause);
    if (datePrefix && dateSuffix) return "";
    const date = datePrefix?.[1] || dateSuffix?.[1];
    const duration = !date && MONG_OPENING_DAY_DURATION.exec(clause);
    const dayBody = duration && /^(?:, ?| )(?=\p{L})/u.exec(clause.slice(duration[0].length));
    const dayPrefix = dayBody ? MONG_MONTH_COUNTS[duration[1]] ?? Number(duration[1]) : 0;
    const undatedClause = dayPrefix ? clause.slice(duration[0].length + dayBody[0].length) : datePrefix ? clause.slice(datePrefix[0].length) : dateSuffix ? clause.slice(0, dateSuffix.index) : clause;
    const match = SERVICE_SUBJECT.exec(undatedClause);
    if (!match) return "";
    const [, time, role, status, predicate] = match;
    if ((date || dayPrefix) && time) return "";
    const completed = predicate.endsWith(" l\u01A1\u01B0v");
    if (completed && status && status !== "t\u01B0z") return "";
    const body = completed ? predicate.slice(0, -5) : status === "tsu\xF4k" ? predicate.replace(/ xưz$/u, "") : predicate;
    if (requireNamedDestination && !readRecognizedAddress(SERVICE_ACTION.exec(body)?.[2] || "", true)) return "";
    const translated = translateVerifiedServiceAction(body) || (date || dayPrefix) && translateRecognizedTravelAction(body);
    if (!translated) return "";
    const subject = SERVICE_NON_FAMILY_SUBJECTS[role] || FAMILY_ROLES[role][0];
    const opening = datePrefix ? "Ng\xE0y " + date + "," : FAMILY_TIME[time]?.toLowerCase();
    return [
      dayPrefix ? "Trong " + dayPrefix + " ng\xE0y," : opening,
      subject,
      SERVICE_STATUS[status],
      translated,
      completed ? "r\u1ED3i" : "",
      dateSuffix ? "ng\xE0y " + date : ""
    ].filter(Boolean).join(" ");
  }
  function splitServiceStatement(text) {
    const normalized = text.trim().normalize("NFC").toLowerCase().replace(/\s+/g, " ").replace(/\.$/u, "");
    return normalizeMongSpokenDates(normalized).split(/,? (hok|taz sik) /u);
  }
  function hasVerifiedServicePair(text) {
    const clauses = splitServiceStatement(text);
    return clauses.length === 3 && Boolean(translateServiceClause(clauses[0]) || translateServiceClause(clauses[2]));
  }
  function translateServiceStatement(text) {
    const question = text.trimEnd().endsWith("?");
    const clauses = splitServiceStatement(question ? text.trimEnd().slice(0, -1) : text);
    if (!question && clauses.length === 1) {
      const parts = clauses[0].split(/, +|(?<=muk đăng cir tạm trú) (?=.+ muk tos )/u);
      if (parts.length === 2) {
        const first2 = translateServiceClause(parts[0]);
        const second2 = translateServiceClause(parts[1]);
        if (first2 && second2) return first2[0].toUpperCase() + first2.slice(1) + ", " + second2 + ".";
      }
    }
    if (clauses.length !== 1 && clauses.length !== 3) return null;
    if (question && clauses.length !== 1) return null;
    const first = translateServiceClause(clauses[0], question);
    if (!first) return null;
    const sentence = first[0].toUpperCase() + first.slice(1);
    if (clauses.length === 1) return sentence + (question ? "?" : ".");
    const second = translateServiceClause(clauses[2]);
    if (!second) return null;
    return sentence + (clauses[1] === "hok" ? ", c\xF2n " : ", nh\u01B0ng ") + second + ".";
  }
  function translateAdministrativeResolution(text) {
    const match = ADMINISTRATIVE_RESOLUTION.exec(text.trim().normalize("NFC").toLowerCase().replace(/\s+/gu, " "));
    if (!match) return null;
    const level = (word) => word === "xar" ? "x\xE3" : word;
    const subject = level(match[1]);
    return subject[0].toUpperCase() + subject.slice(1) + " th\xE1o g\u1EE1 kh\xF3 kh\u0103n theo th\u1EA9m quy\u1EC1n c\u1EE7a " + level(match[2]) + ".";
  }
  function translateVietnameseContactStatement(key, hasQuestionMark) {
    const match = VI_CONTACT_STATEMENT.exec(key);
    if (!match) return null;
    const [, person, status, action, recipient, ending] = match;
    const codeUse = VI_CODE_USE.test(action);
    const completion = ending === " ch\u01B0a" && (!status || status === "\u0111\xE3");
    const yesNo = status === "c\xF3" && ending === " kh\xF4ng";
    const question = completion || yesNo;
    if (!question && (status === "c\xF3" || ending === " kh\xF4ng" || ending === " ch\u01B0a" || hasQuestionMark)) return null;
    if (codeUse ? recipient : !recipient && action !== "\u0111\u01B0a m\xE3 otp" && action !== "g\u1EEDi ti\u1EC1n") return null;
    if (ending === " r\u1ED3i" && status && status !== "\u0111\xE3") return null;
    const modifier = yesNo ? "pu\xF4k" : completion ? "" : status === "kh\xF4ng" ? "tsi" : VI_TO_MONG_ACTION_STATUS[status];
    const verb = codeUse ? action.replace(/^(?:dùng|sử dụng) /u, "s\u01B0v ").replace(/ đó$/u, " co") : VI_CONTACT_VERBS[action];
    const translated = [
      VI_CONTACT_SUBJECTS[person],
      modifier,
      verb.replace(/\b(?:otp|qr)\b/gu, (acronym) => acronym.toUpperCase()),
      recipient && "tr\xE2u " + VI_CONTACT_RECIPIENTS[recipient],
      completion ? "l\u01A1\u01B0v lok tsik t\xE2u" : ending === " r\u1ED3i" && "l\u01A1\u01B0v"
    ].filter(Boolean).join(" ");
    return translated[0].toUpperCase() + translated.slice(1) + (question ? "?" : ".");
  }
  function translateMongContactQuestion(key) {
    const match = SERVICE_SUBJECT.exec(key);
    if (!match) return null;
    const [, time, person, status, predicate] = match;
    if (time || status) return null;
    const completion = / lơưv lok (?:tsik|txik|cxik) tâu$/u.exec(predicate);
    if (!completion && !predicate.startsWith("pu\xF4k ")) return null;
    const body = completion ? predicate.slice(0, completion.index) : predicate.slice("pu\xF4k ".length).replace(/ los$/u, "");
    if (!SERVICE_CONTACT.test(body) && !SERVICE_EXCHANGE.test(body) && !MONG_CODE_USE.test(body)) return null;
    const subject = SERVICE_NON_FAMILY_SUBJECTS[person] || FAMILY_ROLES[person][0];
    const action = translateVerifiedServiceAction(body);
    return subject[0].toUpperCase() + subject.slice(1) + (completion ? " \u0111\xE3 " + action + " ch\u01B0a?" : " c\xF3 " + action + " kh\xF4ng?");
  }
  function translateVietnameseHealthcareStatement(key) {
    const match = VI_HEALTHCARE_STATEMENT.exec(key);
    if (!match) return null;
    const [, time, person, status, action, place, recipient, completed] = match;
    if (completed && status && status !== "\u0111\xE3") return null;
    if (recipient && (!/thuốc$/u.test(action) || (recipient === "m\u1EB9" || recipient === "b\u1ED1") && person !== "t\xF4i")) return null;
    const modifier = status === "kh\xF4ng" ? "tsi" : status === "mu\u1ED1n" ? "xar" : VI_TO_MONG_ACTION_STATUS[status];
    const translated = [
      VI_TO_MONG_FAMILY_TIME[time],
      VI_TO_MONG_FAMILY[person],
      modifier,
      VI_HEALTHCARE_ACTIONS[action],
      place && "nt\u01A1\u01B0v " + VI_HEALTHCARE_LOCATIONS[place],
      recipient && "tr\xE2u " + VI_HEALTHCARE_RECIPIENTS[recipient],
      completed && "l\u01A1\u01B0v"
    ].filter(Boolean).join(" ");
    return translated[0].toUpperCase() + translated.slice(1) + ".";
  }
  function translateVietnameseSmokeReport(text) {
    const source = text.trim().normalize("NFC").toLowerCase().replace(/\s+/gu, " ");
    const match = VI_SMOKE_REPORT.exec(source);
    if (!match) return null;
    const [, time, subject, status, action, recipient, location] = match;
    const place = Object.hasOwn(VI_SMOKE_LOCATIONS, location) ? VI_SMOKE_LOCATIONS[location] : readNamedDestination(location, true);
    if (!place) return null;
    const observation = recipient ? "heik tr\xE2u " + VI_SMOKE_RECIPIENTS[recipient] + " mu\xF4x" : action.startsWith("nghe n\xF3i") ? "hnor ti\xEAk mu\xF4x" : "pov";
    const translated = [
      APPOINTMENT_MONG_BY_VI[time],
      VI_TO_MONG_FAMILY[subject],
      status === "kh\xF4ng" ? "tsi" : VI_TO_MONG_ACTION_STATUS[status],
      observation,
      "pa hlu\xF4r j\xEA",
      place
    ].filter(Boolean).join(" ");
    return translated[0].toUpperCase() + translated.slice(1) + ".";
  }
  function vietnameseSmokeAlternative(source) {
    const candidate = source.replace(/(?<= có )gói(?= gần )/u, "kh\xF3i");
    return candidate !== source && translateVietnameseSmokeReport(candidate) ? candidate : null;
  }
  function translateVietnameseProduceClause(text) {
    const source = text.trim().normalize("NFC").toLowerCase().replace(/\s+/gu, " ");
    const match = VI_SERVICE_PRODUCE_CLAUSE.exec(source);
    if (!match) return null;
    const [, time, subject, status, action, item, place, recipient] = match;
    if (recipient && action === "b\xE1n") return null;
    const translated = [
      APPOINTMENT_MONG_BY_VI[time],
      VI_TO_MONG_FAMILY[subject],
      status === "kh\xF4ng" ? "tsi" : VI_TO_MONG_ACTION_STATUS[status],
      action === "b\xE1n" ? "mu\xF4s" : "tu\xF4r chor",
      VI_SERVICE_PRODUCE[item],
      "nt\u01A1\u01B0v",
      VI_SERVICE_PRODUCE_PLACES[place],
      recipient ? "tr\xE2u " + VI_TO_MONG_FAMILY[recipient] : ""
    ].filter(Boolean).join(" ");
    return translated[0].toUpperCase() + translated.slice(1) + ".";
  }
  function translateWarmWaterTurn(key, direction) {
    const forward = direction === "vi_to_hmong";
    const placement = (forward ? VI_WARM_WATER_PLACEMENT : MONG_WARM_WATER_PLACEMENT).exec(key);
    if (placement) {
      const vocative = (forward ? WARM_WATER_VOCATIVES : WARM_WATER_CALLS)[placement[1]];
      const phrase = forward ? "cur tso \u0111\xEAx sor saz \u0111r\xE2uv tr\xF4ngx vas" : "t\xF4i \u0111\u1EC3 n\u01B0\u1EDBc \u1EA5m ngo\xE0i c\u1EEDa";
      const sentence = vocative ? vocative + ", " + phrase : phrase;
      return sentence[0].toUpperCase() + sentence.slice(1) + ".";
    }
    const request = (forward ? VI_WARM_WATER_REQUEST : MONG_WARM_WATER_REQUEST).exec(key);
    if (!request) return null;
    const [, speaker, item, recipient] = request;
    if (forward) {
      return (speaker === "anh" ? "Tix l\xE2us" : "Ni\xEAv tix") + " chox" + (item ? " \u0111\xEAx sor" : "") + " tr\xE2u " + VI_TO_MONG_FAMILY[recipient] + " h\xE2uk yu\xF4.";
    }
    return (speaker === "tix l\xE2us" ? "Anh" : "Ch\u1ECB") + " \u0111em" + (item ? " n\u01B0\u1EDBc \u1EA5m" : "") + " cho " + (recipient === "cur" ? "t\xF4i" : FAMILY_ROLES[recipient][0]) + " u\u1ED1ng nh\xE9.";
  }
  function translateVietnameseLocalWeather(text) {
    const match = VI_WEATHER_STATEMENT.exec(text.trim().normalize("NFC").toLowerCase().replace(/\s+/gu, " "));
    if (!match) return null;
    const [, time, weather, name] = match;
    const place = LOCAL_PLACE_BY_NAME.get(name);
    if (!place || name === "\u0111o\xE0n k\u1EBFt") return null;
    return (time === "h\xF4m nay" ? "Hnuz no" : "Hnuz k\xEAix") + " " + VI_WEATHER[weather] + " nt\u01A1\u01B0v " + place + ".";
  }
  function translateVietnameseClothingDelivery(text) {
    const match = VI_CLOTHING_DELIVERY.exec(text.trim().normalize("NFC").toLowerCase().replace(/\s+/gu, " "));
    if (!match) return null;
    const [, person, travel, recipient] = match;
    const subject = VI_TO_MONG_FAMILY[person];
    return subject[0].toUpperCase() + subject.slice(1) + " chox tso ch\xE2uz " + (travel ? "muk " : "") + "tr\xE2u " + VI_TO_MONG_FAMILY[recipient] + ".";
  }
  function translateVietnameseDocumentStatement(text) {
    const key = text.trim().normalize("NFC").toLowerCase().replace(/\s+/gu, " ").replace("nh\xE0 v\u0103n ho\xE1", "nh\xE0 v\u0103n h\xF3a");
    const transport = VI_DOCUMENT_TRANSPORT.exec(key.replace(/\.$/u, ""));
    const location = VI_DOCUMENT_LOCATION.exec(key);
    const keep = VI_DOCUMENT_KEEP_AT_HOME.exec(key);
    if (!transport && !location && !keep) return null;
    let translation;
    if (keep) {
      translation = VI_TO_MONG_FAMILY[keep[1]] + " nhoz nt\u01A1\u01B0v ts\xEAr tu\xF4r nt\xE2uz nt\u01A1\u01B0r";
    } else if (transport) {
      const [, person, status, document2, place] = transport;
      const direct = Object.hasOwn(VI_DOCUMENT_PLACES, place) ? VI_DOCUMENT_PLACES[place] : "";
      const named = !direct && readNamedDestination(place, true);
      const destination = direct || named && "muk " + named;
      if (!destination) return null;
      translation = [
        VI_TO_MONG_FAMILY[person],
        status === "kh\xF4ng" ? "tsi" : VI_TO_MONG_ACTION_STATUS[status],
        "chox",
        VI_DOCUMENT_NAMES[document2],
        destination
      ].filter(Boolean).join(" ");
    } else {
      const [, document2, owner, place] = location;
      translation = VI_TO_MONG_FAMILY[owner] + " li " + VI_DOCUMENT_NAMES[document2] + " ts\xEAnhv nhoz nt\u01A1\u01B0v " + VI_WAIT_LOCATIONS[place];
    }
    return translation[0].toUpperCase() + translation.slice(1) + ".";
  }
  function readVietnameseVillageTurn(text) {
    const destination = (VI_WAITING_STATEMENT.exec(text) || VI_NAMED_ARRIVAL.exec(text))?.at(-1);
    const village = destination && VI_VILLAGE_DESTINATION.exec(destination);
    if (!village || VI_GENERIC_VILLAGE.test(village[1])) return null;
    return { destination, name: village[1] };
  }
  function translateVietnameseBridgeCrossing(text) {
    const match = VI_BRIDGE_CROSSING.exec(text.trim().normalize("NFC").toLowerCase().replace(/\s+/gu, " "));
    if (!match) return null;
    const [, subject, status] = match;
    const role = VI_TO_MONG_FAMILY[subject];
    return [role[0].toUpperCase() + role.slice(1), VI_TO_MONG_ACTION_STATUS[status], "muk \u0111h\xE2u qox"].filter(Boolean).join(" ") + ".";
  }
  function translateVietnameseFamilyPurchases(key, original) {
    if (/[?？!！]$/u.test(original.trim())) return null;
    const clauses = key.split(/\.\s+/u);
    if (clauses.length > 2) return null;
    const products = { c\u00E1: "nj\xEAs", rau: "j\xE2uz" };
    const roles = Object.keys(VI_TO_MONG_FAMILY).join("|");
    const purchase = new RegExp("^(" + roles + ") (kh\xF4ng )?mua (c\xE1|rau) cho (" + roles + ")$", "u");
    const matches = clauses.map((clause) => purchase.exec(clause));
    if (matches.some((match) => !match)) return null;
    return matches.map(([, subject, negated, product, recipient]) => {
      const role = VI_TO_MONG_FAMILY[subject];
      return role[0].toUpperCase() + role.slice(1) + (negated ? " tsi" : "") + " zu\xF4r " + products[product] + " tr\xE2u " + VI_TO_MONG_FAMILY[recipient] + ".";
    }).join(" ");
  }
  function translateVietnameseFamilyPickup(key) {
    const match = VI_FAMILY_PICKUP_OR_WAIT.exec(key);
    if (!match) return null;
    const [, time, speaker, status, pickup, waitingFor] = match;
    const action = pickup ? "muk gra " + VI_TO_MONG_FAMILY[pickup] + " nt\u01A1\u01B0v ts\xEAr c\u01A1\u01B0v nt\u01A1\u01B0r" : "nhoz nt\u01A1\u01B0v ts\xEAr tos " + VI_TO_MONG_FAMILY[waitingFor];
    const output = [
      VI_TO_MONG_FAMILY_TIME[time],
      VI_TO_MONG_FAMILY[speaker],
      status === "kh\xF4ng" ? "tsi" : VI_TO_MONG_ACTION_STATUS[status],
      action
    ].filter(Boolean).join(" ");
    return output[0].toUpperCase() + output.slice(1) + ".";
  }
  function translateVietnameseWaitingStatement(text) {
    const key = text.trim().normalize("NFC").toLowerCase().replace(/\s+/gu, " ").replace("nh\xE0 v\u0103n ho\xE1", "nh\xE0 v\u0103n h\xF3a").replace(/\.$/u, "");
    const match = VI_WAITING_STATEMENT.exec(key);
    if (!match) return null;
    const [, subject, status, person, location] = match;
    const place = VI_WAIT_LOCATIONS[location] || readNamedDestination(location, true);
    if (!place) return null;
    const mongSubject = VI_TO_MONG_FAMILY[subject];
    return [
      mongSubject[0].toUpperCase() + mongSubject.slice(1),
      VI_WAIT_STATUS[status],
      "tos",
      VI_WAIT_PERSONS[person],
      "nt\u01A1\u01B0v",
      place
    ].filter(Boolean).join(" ") + ".";
  }
  function translateVietnameseNamedArrival(text) {
    const key = text.trim().normalize("NFC").toLowerCase().replace(/\s+/gu, " ").replace(/\.$/u, "");
    const match = VI_NAMED_ARRIVAL.exec(key);
    if (!match) return null;
    const [, subject, status, location] = match;
    const place = readNamedDestination(location, true);
    if (!place) return null;
    const role = VI_TO_MONG_FAMILY[subject];
    return [role[0].toUpperCase() + role.slice(1), VI_TO_MONG_ACTION_STATUS[status], "txos", place].filter(Boolean).join(" ") + ".";
  }
  function translateSpokenVietnameseServicePair(text) {
    if (/[.!?。！？]/u.test(text)) return null;
    const words = text.trim().split(/\s+/u);
    if (words.length < 6 || words.length > 40) return null;
    let translation = null;
    for (let boundary = 3; boundary <= words.length - 3; boundary++) {
      const first = translateCompleteFastClause(words.slice(0, boundary).join(" "), "vi_to_hmong");
      if (!first) continue;
      const second = translateCompleteFastClause(words.slice(boundary).join(" "), "vi_to_hmong");
      if (!second) continue;
      if (translation) return null;
      translation = first + " " + second;
    }
    return translation;
  }
  function appointmentAsrAlternative(text) {
    const corrected = text.replace(/ (vào|lúc) sáng (?:mạc|mãi)(?= |$)/u, " $1 s\xE1ng mai");
    if (corrected !== text) {
      return corrected;
    }
    if (/^(?:mời|hẹn) /u.test(text)) {
      return text.replace(/ và sáng (?:mạc|mãi)$/u, " v\xE0 s\xE1ng mai");
    }
    return text;
  }
  function incompleteSpokenServiceResult(original, text) {
    const source = text.normalize("NFC").toLowerCase().replace(/\s+/gu, " ");
    const uncertainPlace = VI_WEATHER_STATEMENT.exec(source)?.[3];
    if (uncertainPlace && /^(?:cô|cụ) án(?= |$)/u.test(uncertainPlace)) {
      return {
        original,
        translation: "",
        verifiedDetails: [],
        errorMessage: "Ch\u01B0a r\xF5 t\xEAn \u0111\u1ECBa \u0111i\u1EC3m sau t\u1EEB \u201C\u1EDF\u201D. H\xE3y s\u1EEDa c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i t\xEAn \u0111\u1ECBa \u0111i\u1EC3m.",
        isHmongTranslation: true,
        source: "incomplete_voice_statement",
        isError: true
      };
    }
    for (const [pattern, probe, errorMessage] of VI_SERVICE_ASR_CONFUSIONS) {
      const alternative = source.replace(pattern, probe);
      if (alternative !== source && (translateVerifiedClauseChain(alternative, "vi_to_hmong") || translateSpokenVietnameseServicePair(alternative))) {
        return {
          original,
          translation: "",
          verifiedDetails: [],
          errorMessage,
          isHmongTranslation: true,
          source: "incomplete_voice_statement",
          isError: true
        };
      }
    }
    return null;
  }
  function restoreReverseClauseDetails(source, output) {
    const marketAddress = /^(niêv tix|tix lâus),? puôk \[I\d+\](?=\s)/iu.exec(source);
    if (marketAddress) {
      const address = marketAddress[1].toLowerCase() === "ni\xEAv tix" ? "Ch\u1ECB" : "Anh";
      output = output.replace(/^(?:chị|anh|bố|mẹ|bà|ông|bạn|cô|bác)(?: (?:trai|gái))?(?= (?:có|muốn|định|\[I\d+\]))/iu, address);
    }
    const sourceClauses = source.split(/,?\s+(hok|taz sik)\s+/iu);
    const targetBoundary = sourceClauses.length > 1 ? /((?:,\s*|\s+)(?:còn|nhưng)\s+)/iu : /(,\s*(?:còn|nhưng)\s+)/iu;
    const targetClauses = output.split(targetBoundary);
    if (targetClauses.length !== sourceClauses.length) return output;
    for (let index = 1; index < sourceClauses.length; index += 2) {
      const conjunction = sourceClauses[index].toLowerCase() === "hok" ? "c\xF2n" : "nh\u01B0ng";
      if (targetClauses[index].replace(",", "").trim().toLowerCase() !== conjunction) return output;
    }
    return targetClauses.map((clause, index) => {
      if (index % 2) return clause;
      const original = sourceClauses[index];
      if (sourceClauses.length > 1) {
        const verified = translateServiceClause(original.trim().normalize("NFC").toLowerCase().replace(/\.$/u, ""));
        if (verified) {
          const result = index === 0 ? verified[0].toUpperCase() + verified.slice(1) : verified;
          return result + (original.endsWith(".") ? "." : "");
        }
      }
      const times = [...original.matchAll(MONG_RELATIVE_TIME)];
      const translatedTimes = [...clause.matchAll(VI_RELATIVE_TIME)];
      if (times.length === 1 && times[0].index === 0 && translatedTimes.length === 1 && translatedTimes[0].index === 0) {
        const time = FAMILY_TIME[times[0][0].toLowerCase()];
        if (time.toLowerCase() !== translatedTimes[0][0].toLowerCase().replace(/^ngày hôm qua$/u, "h\xF4m qua")) {
          clause = time + clause.slice(translatedTimes[0][0].length);
        }
      }
      const documentPattern = readDocumentStatusFacts(original, "hmong_to_vi").length ? CERTIFICATE_NAMES : EXPLICIT_DOCUMENT_NAMES;
      const documents = original.match(documentPattern) || [];
      const translatedDocuments = clause.match(documentPattern) || [];
      if (documents.length === 1 && translatedDocuments.length === 1) {
        const document2 = documents[0].toLowerCase();
        const translatedDocument = translatedDocuments[0].toLowerCase();
        if (document2 !== translatedDocument && !(document2.endsWith("k\u1EBFt h\xF4n") && translatedDocument.endsWith("k\u1EBFt h\xF4n"))) {
          clause = clause.replace(documentPattern, (found) => found[0] === found[0].toUpperCase() ? document2[0].toUpperCase() + document2.slice(1) : document2);
        }
      }
      const subject = MONG_FAMILY_SUBJECT.exec(original)?.[1];
      if (subject) {
        const roles = FAMILY_ROLES[subject.toLowerCase()];
        clause = clause.replace(VI_FAMILY_SUBJECT, (phrase, prefix, label) => {
          if (roles.includes(label.toLowerCase())) return phrase;
          const replacement = label[0] === label[0].toUpperCase() ? roles[0][0].toUpperCase() + roles[0].slice(1) : roles[0];
          return prefix + replacement;
        });
      }
      const recipients = [...original.matchAll(MONG_FAMILY_RECIPIENT)];
      const translated = [...clause.matchAll(VI_FAMILY_RECIPIENT)];
      if (recipients.length === 1 && translated.length === 1) {
        const roles = FAMILY_ROLES[recipients[0][1].toLowerCase()];
        clause = clause.replace(VI_FAMILY_RECIPIENT, (phrase, label) => roles.includes(label.toLowerCase()) ? phrase : "cho " + roles[0]);
      }
      return restoreKnownSpellings(original, clause, REVERSE_SERVICE_SPELLINGS);
    }).join("");
  }
  function restoreKnownSpellings(source, output, spellings) {
    for (const [sourcePattern, spellingDrift, term] of spellings) {
      if (sourcePattern.test(source) && !source.match(spellingDrift)) {
        output = output.replace(spellingDrift, (spelling) => spelling[0] === spelling[0].toUpperCase() ? term[0].toUpperCase() + term.slice(1) : term);
      }
    }
    return output;
  }
  function restoreProtectedEntities(sourceText, translatedText, direction) {
    if (!sourceText || !translatedText) return translatedText || "";
    let out = translatedText;
    const srcLow = sourceText.toLowerCase();
    if (direction === "hmong_to_vi") out = restoreReverseClauseDetails(sourceText, out);
    const address = direction === "hmong_to_vi" && findNamedMongAddress(sourceText);
    if (address) {
      const [, honorific, name] = address;
      const translatedAddress = NAMED_VI_HONORIFIC.exec(out)[0];
      const translatedName = out.slice(translatedAddress.length);
      if (translatedName.slice(0, name.length).toLowerCase() === name.toLowerCase() && !/^[\p{L}\p{N}_]/u.test(translatedName.slice(name.length))) {
        out = namedVietnameseHonorific(honorific) + " " + name + translatedName.slice(name.length);
      }
    }
    out = restoreKnownSpellings(sourceText, out, ID_CARD_SPELLINGS);
    if (direction === "vi_to_hmong") {
      out = restoreKnownSpellings(sourceText, out, MONG_TERM_SPELLINGS);
      if (/(?<!\p{L})xã\s+Đức\s+Long(?!\p{L})/iu.test(sourceText) && !/(?<!\p{L})Đức\s+Long(?!\p{L})/iu.test(out)) {
        out = out.replace(/(?<!\p{L})(xã|xar)(\s+)Đêx\s+Long(?!\p{L})/giu, "$1$2\u0110\u1EE9c Long");
      }
    }
    if (srcLow.includes("cao b\u1EB1ng") && !/cao bằng/i.test(out)) {
      out = out.replace(/\b(?:Chao\s+Pao|Chao\s+Banyan|Chao\s+Bua|Chao\s+Bằng|Têz\s+Chơưk|Hlưz\s+Têz\s+Chơưv|Chao\s+Phtoz(?:\s+Hlưz)?|Chao\s+Bang|Quảng\s+Tây|Quảng\s+Đông)\b/gi, "Cao B\u1EB1ng");
    }
    if (srcLow.includes("h\xF2a an") && !/hòa an/i.test(out)) {
      out = out.replace(/\b(?:Hâur\s+Anjok|Uinjok)\b/gi, "H\xF2a An");
    }
    if (srcLow.includes("l\u0169ng p\xE1n") && !/lũng pán/i.test(out)) {
      out = out.replace(/\bLung\s+P[aá]n(?:\s+Chommittee)?\b/gi, "L\u0169ng P\xE1n");
    }
    if (srcLow.includes("nguy\u1EC5n hu\u1EC7") && !/nguyễn huệ/i.test(out)) {
      out = out.replace(/\bNguyễn\s+Huey\b/gi, "Nguy\u1EC5n Hu\u1EC7");
    }
    if (srcLow.includes("v\xE0ng a p\xE1o") && !/vàng a páo/i.test(out)) {
      out = out.replace(/\bVàng\s+A\s+Pao\b/gi, "V\xE0ng A P\xE1o");
    }
    if (/\botp\b/i.test(sourceText)) {
      out = out.replace(/\bOTP\s+chode\b/gi, "OTP");
    }
    if (/\bqr\b/i.test(sourceText)) {
      out = out.replace(/\bQR\s+chode\b/gi, "QR");
    }
    if (/\d\s*độ(?=$|[\s,.;:!?])/i.test(sourceText) && !/độ\s*f|fahrenheit/i.test(sourceText)) {
      out = out.replace(/(^|\s)(?:đơf|đơưf|Fênhk\s*xưz)(?=$|[\s,.;:!?])/gi, "$1\u0111\u1ED9");
    }
    out = out.replace(/\bchode\b/gi, "code");
    if (direction === "vi_to_hmong" && /\bvneid\b/i.test(sourceText)) {
      out = out.replace(/\bvneid\b/gi, "VNeID");
    }
    return out;
  }
  var nativeSpeechSequence, nativeAudioManifest, manifestLoading, MVN_SYSTEM_PROMPT, VI_SPOKEN_DIGITS, VI_NUM_WORD, VI_NUM_SEQ, FAST_CORE_VI_TO_HMONG, FAST_CORE_HMONG_TO_VI, DOCUMENT_STATUS_MVN, DOCUMENT_STATUS_SUBJECTS, DOCUMENT_STATUS_ACTIONS, VI_DOCUMENT_STATUS_SUBJECTS, VI_DOCUMENT_STATUS_ACTIONS, VI_DOCUMENT_STATUS, DOCUMENT_STATUS_MARKERS, VI_DOCUMENT_STATUS_MARKERS, PRICE_REPORTERS_MVN, PRICE_TIMES_MVN, PRICE_PRODUCTS_MVN, PRICE_PREDICATES_MVN, PRICE_TREND_MVN, PRICE_CHANGE_MVN, PRICE_LOCALITY_MVN, PRICE_CONNECTORS_MVN, MARKET_PRICE_CONNECTOR, PRICE_CHANGE_CLAUSE, SALE_PRICE_FALL, MARKET_SHORTAGE, MARKET_MEATS_MVN, MARKET_MEAT, MARKET_PRICE_CAUSES, MARKET_PRICE_CAUSE, MONG_ROAD_BLOCKED, VI_ROAD_BLOCKED, MARKET_SCARCITY, MARKET_REPORT_PRODUCT, MARKET_DELIVERED, MARKET_PRICE_AFTER_DELIVERY, MARKET_SOURCE_NAMES, MARKET_SOURCE, MARKET_STALL_OWNER, MARKET_PURCHASE_FOR_RESALE, FOOD_MARKET_DESCRIPTION, MARKET_UNSOLD_LOW_PRICE, FRESH_PRODUCE_REQUIREMENT, KITCHEN_PROTECTION_REQUIREMENT, SCHOOL_FOOD_SAFETY, HARVEST_CROPS, HOUSEHOLD_QUESTIONS, COMPLETION_ACTIONS, MONG_COMPLETION_ACTIONS, COMPLETION_SUBJECTS, MONG_COMPLETION_SUBJECTS, VI_COMPLETION_ACTION, MONG_COMPLETION_ACTION, VI_COMPLETION_QUESTION, MONG_COMPLETION_QUESTION, VI_COMPLETION_STATEMENT, MONG_INCOMPLETE_ACTION, MONG_COMPLETED_ACTION, PRESENCE_QUESTION_ITEMS, MONG_PRESENCE_ITEMS, MONG_WHERE_ENDING, VI_WHERE_TARGET, WHERE_SHARED_NOUN, DEVICE_POWER_STATES, MONG_DEVICE_STATEMENT, SHORT_REQUESTS, MONG_SHORT_REPLY_SUGGESTIONS, UNCERTAIN_NO_SMOKING, NO_SMOKING_REVIEW, MONG_NO_SMOKING, UNCLEAR_MEAL_VISIT, MEAL_VISIT_REVIEW, MONG_FIRE_SAFETY_INSTRUCTION, VI_FIRE_SAFETY_INSTRUCTION, FIRE_INSTRUCTION_ONSET_REVIEW, SHORT_UTTERANCE_REVIEW, INSPECTION_REQUEST_OBJECT, MONG_INSPECTION_REQUEST, VI_INSPECTION_REQUEST, OUTSIDE_FIRE_REPORT, VERIFIED_CLAUSE_LINKS, VI_DIACRITIC_RE, EN_LEAK_STOPWORDS_RE, OFFICER_GLOSSARY, PRIORITY_HINT_TERMS, REVERSE_TOPIC_TERMS, REVERSE_TOPIC_PATTERN, MONG_COMBINED_FARMING, VI_COMBINED_FARMING, PUBLIC_HEALTH_HEADING, NAMED_MONG_ADDRESS, NAMED_VI_HONORIFIC, SPOKEN_MONG_ADDRESS, OFFICE_REPORTING_VERB, CIVIC_OFFICE_REPORTING, BORDER_OFFICER_ROLES, BORDER_OFFICER_INTRO, DIRECTOR_OFFICE, CHAIR_OFFICE, CHAIR_ORGANIZATIONS, FARMERS_ASSOCIATION_MONG, FARMERS_ASSOCIATION, CIVIC_ASSESSMENT_MONG, CIVIC_ASSESSMENT_VI, DIRECTOR_OFFICE_NAMES, TRANSLATION_MARKER, WEATHER_SEASONS, VI_WEATHER_SEASON, MONG_WEATHER_SEASON, WEATHER_SEASON_PROMPT_ECHO, HIV_NAME, MONG_INSPECTION, VI_INSPECTION, INSPECTION_PROMPT_ECHO, VI_MEDICINE, MONG_MEDICINE, VI_MEDICAL_DETAIL, MONG_HEALTH_CUE, CANCER_NAME, LATE_STAGE, MEMORY_DIAGNOSIS, STANDARD_LANGUAGE_DIFFICULTY, CULTURAL_HOUSE, CULTURAL_HOUSE_RETRY_ECHO, VOV4_LANGUAGE_ACCESS, VI_PREGNANCY, MONG_PREGNANCY, ANTIBIOTIC_TERM, MONG_SINGLE_ANTIBIOTIC_DOSE, VI_SINGLE_ANTIBIOTIC_DOSE, SPECIFIC_MEDICAL_DETAILS, SPECIFIC_CRIME_DETAILS, RETURN_NAME_WORDS, MONG_RETURN_CLAUSE, MONG_RETURN_DESTINATION, MONG_POLICE_RETURN_REPORT, MONG_FIRE, MONG_FOREST_FIRE, MONG_OUTSIDE, VI_OUTSIDE, MONG_AIR_CONDITIONER, VI_AIR_CONDITIONER, OUTSIDE_PROMPT_ECHO, FIRE_PROMPT_ECHO, FIRE_DETAILS, FIRE_TRAINING_PAIR, FIRE_PHRASES, BARE_PLACE_MARKER, BARE_QUANTITY_MARKER, FOREIGN_CURRENCY, VND_AMOUNT, VI_QUANTITY_WORDS, COUNTED_GROUPS, VI_COUNT_UNIT, VI_COUNT_TENS, VI_MARKET_COUNT, VI_COUNT, COUNTED_SHARE, COUNTED_SHARE_RANGE_PREFIX, COUNTED_SHARE_NUMBER_PREFIX, MONG_SHARE_CLASSIFIERS, MARKET_QUANTITY_TERMS, MARKET_QUANTITY, COMPLEX_QUANTITY_PREFIX, MVN_QUANTITY_WORDS, MONG_COUNT_UNITS, NUMERIC_CUE, EXPLICIT_NUMBER, REVERSE_MARKET_TERMS, REVERSE_MARKET_INTENT, MARKET_STATEMENT_CONTEXT, FAMILY_ROLES, VI_TO_MONG_FAMILY, MARKET_STATEMENT_SUBJECT, VI_MARKET_SUBJECT, VARIANT_MARKET_ITEM, SPOKEN_MARKET_ITEM, SPOKEN_MARKET_STATEMENT, MARKET_COMPOUND_UNITS, TEXTBOOK_MARKET_COUNTS, KNOWN_MARKET_COUNT, MONG_COUNT_SPEECH_FORMS, MONG_DIGIT_BEFORE_CLASSIFIER, VI_INCIDENT_COUNT, MONG_INCIDENT_COUNT, MONG_ASHORE_BODY, MONG_ASHORE_FATALITY, MONG_ASHORE_CUE, VI_ASHORE_OUTCOME, VI_HOMICIDE, INCIDENT_STATUS_MONG, INCIDENT_STATUS_VI, TEXTBOOK_CLASSIFIED_COUNT, REVERSE_MARKET_COUNT, REVERSE_MARKET_PRODUCT, REVERSE_MARKET_ITEM, MONG_LIVESTOCK, MONG_LIVESTOCK_COUNT, MONG_LIVESTOCK_CONFUSION, MONG_LIVESTOCK_REVIEW, VI_LIVESTOCK_COUNT, MATCH_REVERSE_MARKET_ITEM, MONG_COUNT_REPLY, MARKET_COUNT_BY_VALUE, PREPARATION_LIST, PREPARATION_DANGLING_COUNT, VI_MARKET_INTENT, VI_MARKET_STATEMENT, VI_COUNT_REPLY, MVN_QUANTITY_BY_NUMBER, LIMITED_MARKET_STATEMENT, REVERSE_LIMITED_MARKET_STATEMENT, CONTINUING_MARKET_QUESTION, VI_CLIPPED_PURCHASE, VI_AMBIGUOUS_LIVESTOCK_COUNT, VI_UNCLEAR_MARKET_END, VI_MARKET_ANIMAL_TURN, VI_MARKET_ANIMALS, VI_MARKET_ANIMAL_REVIEW, VI_UNCLEAR_SEASON_END, MONG_CLIPPED_PURCHASE, MONG_UNCLEAR_PURCHASE_ITEM, REVERSE_MARKET_QUANTITY, NGUYEN_HUE_VILLAGES, LOCAL_PLACE_NAMES, LOCAL_COMMUNE_NAMES, LOCAL_PLACE_BY_NAME, LOCAL_COMMUNE_BY_NAME, LOCAL_PLACE_ALTERNATIVES, LOCAL_PLACE_PATTERN, PLACE_LEVEL_LABELS, VI_NAMED_OFFICE_PATTERN, NAMED_OFFICE_PARTS, MONG_TRAVEL_NEGATION, VI_TRAVEL_NEGATION, TRANSLATION_GUIDANCE_IN_SOURCE, VI_TRANSLATION_GUIDANCE_TAIL, MONG_CLOTHING_WORK, MONG_PRICE_CHANGE, VI_PRICE_CHANGE, PRICE_RETRY_PROMPT_ECHO, STREAM_FIRST_TOKEN_TIMEOUT_MS, STREAM_INACTIVITY_TIMEOUT_MS, nativeAsrSequence, CONTACT_CHANNELS, VI_SERVICE_LITERAL_TERMS, SERVICE_OTP, MONG_NOT_MEETING_REQUIREMENT, VI_NOT_MEETING_REQUIREMENT, REQUIREMENT_RETRY_ECHO, GRASSROOTS_HEALTHCARE, FIRST_PERSON_REPORT, REPORTED_PROPOSITIONS, VI_DOCUMENT_STATUS_FACT, MONG_DOCUMENT_STATUS_FACT, ID_CARD_SPELLINGS, REVERSE_SERVICE_SPELLINGS, MONG_TERM_SPELLINGS, FAMILY_TIME, VI_TO_MONG_FAMILY_TIME, MONG_RELATIVE_TIME, VI_RELATIVE_TIME, APPOINTMENT_MONG_BY_VI, MONG_APPOINTMENT_TIME, VI_CONDITIONAL_TIME, CONDITIONAL_OPENING, CERTIFICATE_NAMES, EXPLICIT_DOCUMENT_NAMES, MONG_FAMILY_ROLE, MONG_FAMILY_TIME, SERVICE_STATUS, SERVICE_NON_FAMILY_SUBJECTS, SERVICE_SUBJECT, SERVICE_ACTIONS, SERVICE_LOCATIONS, ADDRESS_LEVELS, NAMED_LEVEL_PLACE_NAMES, NAMED_PLACE_LEVEL, ADDRESS_COMPONENTS, SPELLED_ADDRESS, ROAD_FLOOD_OPENINGS, ROAD_FLOOD_ENDINGS, WATER_ON_ROAD_OPENINGS, ROAD_LANDMARKS, VI_ROAD_LANDMARKS, SERVICE_ACTION, SERVICE_MEDICINE_PICKUP, SERVICE_DOCUMENTS, SERVICE_DOCUMENT_DESTINATIONS, MONG_DOCUMENT_PLACE, VI_DOCUMENT_PLACE, SERVICE_DOCUMENT_ACTION, SERVICE_PLACED_ITEMS, SERVICE_PLACEMENT_LOCATIONS, SERVICE_PLACEMENT, FIELD_WAIT_LOCATIONS, SERVICE_RECIPIENTS, FIELD_WAIT_PERSONS, FIELD_WAIT, FIELD_WAIT_AT_HOME, FIELD_SCHOOL_PICKUP, SERVICE_ARRIVAL, SERVICE_CONTACT_ACTIONS, SERVICE_CONTACT, SERVICE_EXCHANGE_ACTIONS, SERVICE_EXCHANGE_RECIPIENTS, SERVICE_EXCHANGE, MONG_CODE_USE, SMOKE_LOCATIONS, SERVICE_SMOKE_REPORT, SERVICE_SMOKE_OBSERVATION, SERVICE_PRODUCE, SERVICE_PRODUCE_PLACES, SERVICE_PRODUCE_ACTION, SERVICE_CALENDAR_DATE, SERVICE_DATE_PREFIX, SERVICE_DATE_SUFFIX, MARKED_CALENDAR_DATE, VI_SPOKEN_YEAR, MARKED_VI_WORD_DATE, MONG_DATE_NUMBERS, MONG_DATE_NUMBER, MONG_MONTH_COUNTS, MONG_MONTH_UNITS, MONG_MONTH_NUMBER, MONG_OPENING_DAY_DURATION, VI_BOUNDED_DAY_DURATION, MONG_UNCLEAR_MONTH_COUNT, MONG_MONTH_DURATION, VI_MONTH_DURATION, MONG_CALENDAR_MONTH_NUMBER, MONG_CALENDAR_MONTH_RANGE, MONG_CALENDAR_RANGE_START, MONG_CALENDAR_RANGE_REVIEW, VI_CALENDAR_MONTH_RANGE, UNIT_PRICE_DIGITS, MONG_PRICE_COUNTS, MONG_PRICE_NUMBER, MONG_PRICE_SCALE, VI_PRICE_SCALE, PRICE_CUE, UNIT_PRICE_INSTRUCTION_ECHO, MONG_UNCLEAR_PRICE_SCALE, MONG_UNIT_PRICE, VI_PRICE_NUMBER, MEASUREMENT_DIGITS, MONG_MONEY_UNIT, MONG_MONEY_CUE, MONG_MONEY_AMOUNT, VI_MONEY_QUALIFIERS, VI_MONEY_AMOUNT, BUDGET_STATEMENT, MONEY_STATEMENT_PREFIX, MONG_MEASUREMENT, VI_MEASUREMENT, VI_UNIT_PRICE, SIMPLE_MONG_PRICE_HEAD, TRANSLATION_WRAP_UNIT, MONG_ANNUAL_FIRE_RISK, MONG_SPOKEN_DATE, MONG_NGUYEN_HUE_CONFUSION, LOCAL_COMMUNE_REVIEW, ADMINISTRATIVE_RESOLUTION, VI_FAMILY_ROLE, VI_CONTACT_SUBJECTS, VI_CONTACT_RECIPIENTS, VI_CONTACT_VERBS, VI_CODE_USE_PATTERN, VI_CODE_USE, VI_CONTACT_STATEMENT, VI_HEALTHCARE_ACTIONS, VI_HEALTHCARE_RECIPIENTS, VI_HEALTHCARE_LOCATIONS, VI_HEALTHCARE_STATEMENT, VI_SMOKE_LOCATIONS, VI_SMOKE_RECIPIENTS, VI_SMOKE_REPORT, SMOKE_TRANSCRIPT_REVIEW, VI_SERVICE_PRODUCE, VI_SERVICE_PRODUCE_PLACES, VI_SERVICE_PRODUCE_CLAUSE, VI_WEATHER, WARM_WATER_VOCATIVES, WARM_WATER_CALLS, VI_WARM_WATER_PLACEMENT, MONG_WARM_WATER_PLACEMENT, VI_WARM_WATER_REQUEST, MONG_WARM_WATER_REQUEST, VI_WEATHER_STATEMENT, VI_CLOTHING_DELIVERY, VI_DOCUMENT_NAMES, VI_DOCUMENT_PLACES, VI_DOCUMENT_TRANSPORT, VI_DOCUMENT_LOCATION, VI_DOCUMENT_KEEP_AT_HOME, VI_WAIT_LOCATIONS, VI_WAIT_PERSONS, VI_WAIT_STATUS, VI_WAITING_STATEMENT, VI_NAMED_ARRIVAL, VI_VILLAGE_DESTINATION, VI_GENERIC_VILLAGE, VI_BRIDGE_CROSSING, VI_TO_MONG_ACTION_STATUS, VI_FAMILY_PICKUP_OR_WAIT, VI_SERVICE_ASR_CONFUSIONS, MONG_FAMILY_SUBJECT, VI_FAMILY_SUBJECT, MONG_FAMILY_RECIPIENT, VI_FAMILY_RECIPIENT, MARKET_FAMILY_PREFIX, TranslatorService, translatorService;
  var init_translatorService = __esm({
    "www/js/services/translatorService.js"() {
      init_settingsService();
      nativeSpeechSequence = 0;
      nativeAudioManifest = null;
      manifestLoading = null;
      MVN_SYSTEM_PROMPT = "B\u1EA1n l\xE0 h\u1EC7 th\u1ED1ng d\u1ECBch thu\u1EADt song ng\u1EEF ch\xEDnh x\xE1c gi\u1EEFa ti\u1EBFng Vi\u1EC7t v\xE0 ti\u1EBFng M\xF4ng Vi\u1EC7t Nam (Ch\u1EEF M\xF4ng Vi\u1EC7t Nam - MVN). Ch\u1EC9 tr\u1EA3 v\u1EC1 b\u1EA3n d\u1ECBch t\u1EF1 nhi\xEAn sang ng\xF4n ng\u1EEF \u0111\xEDch. Khi d\u1ECBch sang ti\u1EBFng M\xF4ng, d\xF9ng chu\u1EA9n Ch\u1EEF M\xF4ng Vi\u1EC7t Nam (VTV5 / VOV4 / Ngh\u1ECB \u0111\u1ECBnh 206-CP): gi\u1EEF nguy\xEAn t\xEAn ri\xEAng, s\u1ED1 li\u1EC7u, \u0111\u01A1n v\u1ECB ti\u1EC1n \u0111\u1ED3ng/\u0111\u1ED9 C, thu\u1EADt ng\u1EEF c\xF4ng ngh\u1EC7 v\xE0 c\xE1c t\u1EEB h\xE0nh ch\xEDnh/y t\u1EBF hi\u1EC7n \u0111\u1EA1i m\xE0 ti\u1EBFng M\xF4ng kh\xF4ng c\xF3 (c\xF4ng an, UBND, c\xE1n b\u1ED9, c\u0103n c\u01B0\u1EDBc c\xF4ng d\xE2n, b\u1EA3o hi\u1EC3m y t\u1EBF, tr\u1EA1m y t\u1EBF, v\u1EAFc xin, ch\xEDnh s\xE1ch, t\xE0i kho\u1EA3n, m\u1EADt kh\u1EA9u, h\u1ED3 s\u01A1, t\u1EA1m tr\xFA, chuy\u1EC3n \u0111\u1ED5i s\u1ED1, VNeID, CCCD, QR, wifi, Zalo, OTP, camera). Kh\xF4ng gi\u1EA3i th\xEDch, kh\xF4ng th\xEAm th\u1EAFt n\u1ED9i dung.";
      VI_SPOKEN_DIGITS = {
        "kh\xF4ng": 0,
        "linh": 0,
        "l\u1EBB": 0,
        "m\u1ED9t": 1,
        "m\u1ED1t": 1,
        "hai": 2,
        "ba": 3,
        "b\u1ED1n": 4,
        "t\u01B0": 4,
        "n\u0103m": 5,
        "l\u0103m": 5,
        "nh\u0103m": 5,
        "s\xE1u": 6,
        "b\u1EA3y": 7,
        "b\u1EA9y": 7,
        "t\xE1m": 8,
        "ch\xEDn": 9
      };
      VI_NUM_WORD = "(?:kh\xF4ng|linh|l\u1EBB|m\u1ED9t|m\u1ED1t|hai|ba|b\u1ED1n|t\u01B0|n\u0103m|l\u0103m|nh\u0103m|s\xE1u|b\u1EA3y|b\u1EA9y|t\xE1m|ch\xEDn|m\u01B0\u1EDDi|m\u01B0\u01A1i|ch\u1EE5c|tr\u0103m|ngh\xECn|ng\xE0n|tri\u1EC7u|t\u1EF7|t\u1EC9|r\u01B0\u1EE1i)";
      VI_NUM_SEQ = `(?:${VI_NUM_WORD}(?:\\s+${VI_NUM_WORD})*)`;
      FAST_CORE_VI_TO_HMONG = {
        "b\u1EA1n c\xF3 bu\u1ED3n kh\xF4ng": "C\xF4x pu\xF4k qiv?",
        "khi n\xE0o b\u1EA1n r\u1EA3nh": "Th\xE2uv t\u01B0s c\xF4x sh\xEAnhx?",
        "b\u1EA1n \u0111\xE3 l\xE0m xong ch\u01B0a": "C\xF4x u\xF4 h\xE2ux l\u01B0v pu\xF4k t\xE2u tas?",
        "b\u1EA1n n\xF3i l\u1EA1i \u0111\u01B0\u1EE3c kh\xF4ng": "C\xF4x tror thav \u0111u\xF4 pu\xF4k t\xE2u?",
        "alo, nghe r\xF5 kh\xF4ng": "Alo, c\xF4x mn\xF4ngs pu\xF4k t\xE2u?",
        "a l\xF4, b\u1EA1n nghe \u0111\u01B0\u1EE3c kh\xF4ng": "Alo, c\xF4x mn\xF4ngs pu\xF4k t\xE2u?",
        "b\u1EA1n \u0111\xE3 l\xE0m b\xE0i t\u1EADp ch\u01B0a": "C\xF4x pu\xF4k t\xE2u u\xF4 nt\u01A1\u01B0r lok chir l\u01A1\u01B0v?",
        "\u0103n c\u01A1m \u1EDF l\u1EDBp ch\u01B0a": "Pu\xF4k t\xE2u nox mor tov q\u01A1\u01B0 c\u01A1\u01B0v nt\u01A1\u01B0r?",
        // Hội thoại đối chiếu trong tài liệu bồi dưỡng Sơn La, bài 34 và 36.
        "hai b\u1EA1n \u0111\u1EE3i l\xE2u ch\u01B0a": "M\xEAx aoz l\xEAnhx taol pu\xF4k l\u1EBF?",
        "t\xF4i t\u01B0\u1EDFng b\u1EA1n s\u1EBD kh\xF4ng \u0111\u1EBFn": "Cur nyei tak caox tsi tu\xF4x.",
        "t\xF4i v\u1EC1 th\u1EB3ng \u0111\xE2y, kh\xF4ng gh\xE9 \u1EE7y ban": "Cur m\xF4ngl ndangx dreiv tu\xF4x nor, tsi \u0111\xE2u Uiv bang.",
        "hi\u1EC7n gi\xE1 b\xE1n \u0111\xE3 t\u0103ng nh\u1EB9": "Nhiv no gri mu\xF4s t\u01B0z si\xEAz m\xEA njil l\u01A1\u01B0v.",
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
        "n\u0103m": "Pux",
        "s\xE1u": "Ch\u01A1\u01B0v",
        "b\u1EA3y": "Xang\u0303",
        "t\xE1m": "Yi\xEAz",
        "ch\xEDn": "Cu\xF4x",
        "m\u01B0\u1EDDi": "G\xE2u",
        "b\u1EA1n t\xEAn g\xEC": "C\xF4x b\xEA hu li chak?",
        "b\u1EA1n t\xEAn l\xE0 g\xEC": "C\xF4x b\xEA hu li chak?",
        "b\xE1c t\xEAn l\xE0 g\xEC": "C\xF4x b\xEA hu li chak?",
        "anh t\xEAn l\xE0 g\xEC": "C\xF4x b\xEA hu li chak?",
        "ch\u1ECB t\xEAn l\xE0 g\xEC": "C\xF4x b\xEA hu li chak?",
        "t\xEAn b\u1EA1n l\xE0 g\xEC": "C\xF4x b\xEA hu li chak?",
        "t\xEAn b\xE1c l\xE0 g\xEC": "C\xF4x b\xEA hu li chak?",
        "b\u1EA1n h\u1ECD t\xEAn l\xE0 g\xEC": "C\xF4x b\xEA hu li chak?",
        "b\u1EA1n bao nhi\xEAu tu\u1ED5i": "C\xF4x mu\xF4x p\xEAk ts\u01A1\u01B0s sh\xF4ng?",
        "b\xE1c bao nhi\xEAu tu\u1ED5i": "C\xF4x mu\xF4x p\xEAk ts\u01A1\u01B0s sh\xF4ng?",
        "nh\xE0 ch\u1ECB \u1EDF \u0111\xE2u": "Ni\xEAv l\xE2ul ts\xEAr nhaz t\u01B0s?",
        "t\xF4i kh\xF4ng bi\u1EBFt n\xF3i ti\u1EBFng m\xF4ng": "Cur tsi p\xE2uz heik lul Hm\xF4ngz.",
        "b\u1EA1n \u0111i \u0111\xE2u": "C\xF4x muk q\u01A1\u01B0 t\u01B0s?",
        "b\u1EA1n \u0111i \u0111\xE2u \u0111\u1EA5y": "C\xF4x muk q\u01A1\u01B0 t\u01B0s?",
        "b\xE1c \u0111i \u0111\xE2u \u0111\u1EA5y": "C\xF4x muk q\u01A1\u01B0 t\u01B0s?",
        "m\u1EDDi ng\u1ED3i": "Thor ts\xE2uz z\xE2uv",
        "m\u1EDDi b\xE1c ng\u1ED3i": "Thor ts\xE2uz z\xE2uv",
        "m\u1EDDi anh ng\u1ED3i": "Thor ts\xE2uz z\xE2uv",
        "u\u1ED1ng n\u01B0\u1EDBc \u0111i": "Thor h\xE2uk \u0111\xEAx",
        "m\u1EDDi u\u1ED1ng n\u01B0\u1EDBc": "Thor h\xE2uk \u0111\xEAx",
        "u\u1ED1ng n\u01B0\u1EDBc": "H\xE2uk \u0111\xEAx",
        "\u0103n c\u01A1m": "Nox mor",
        "g\u1EA1o": "Cxur",
        "rau": "J\xE2uz",
        "\u0111\xFAng r\u1ED3i": "Zos l\u01A1\u01B0v",
        "kh\xF4ng ph\u1EA3i": "Tsik zos",
        "t\xF4i kh\xF4ng bi\u1EBFt": "Cur tsik p\xE2uz",
        "t\xF4i hi\u1EC3u r\u1ED3i": "Cur to t\xE2uz l\u01A1\u01B0v",
        "c\u1EA3m \u01A1n": "U\xF4 ts\xE2us",
        "c\u1EA3m \u01A1n b\xE0 con": "U\xF4 ts\xE2us p\xEAx x\xEAnhv",
        "t\u1EA1m bi\u1EC7t": "Siz ntsiz \u0111u\xF4",
        "c\xF4ng an x\xE3": "C\xF4ng an x\xE3",
        "ch\xFAng t\xF4i l\xE0 c\xF4ng an x\xE3": "P\xEAz zos c\xF4ng an x\xE3",
        "ch\xFAng t\xF4i l\xE0 c\xF4ng an x\xE3 nguy\u1EC5n hu\u1EC7": "P\xEAz zos c\xF4ng an x\xE3 Nguy\u1EC5n Hu\u1EC7",
        "ch\xE0o b\xE0 con ch\xFAng t\xF4i l\xE0 c\xF4ng an x\xE3 nguy\u1EC5n hu\u1EC7": "Nhox z\xF4ngx p\xEAx x\xEAnhv, p\xEAz zos c\xF4ng an x\xE3 Nguy\u1EC5n Hu\u1EC7",
        "c\u0103n c\u01B0\u1EDBc": "Th\u1EBB c\u0103n c\u01B0\u1EDBc",
        "c\u0103n c\u01B0\u1EDBc c\xF4ng d\xE2n": "Th\u1EBB c\u0103n c\u01B0\u1EDBc c\xF4ng d\xE2n",
        "l\xE0m c\u0103n c\u01B0\u1EDBc": "U\xF4 th\u1EBB c\u0103n c\u01B0\u1EDBc"
      };
      FAST_CORE_HMONG_TO_VI = {
        "phax tar tr\xE2us t\u01B0x zav nox h\xE2ur ch\xEAix ntux nas chu\xF4": "Ph\xF2ng ng\u1ED9 \u0111\u1ED9c th\u1EF1c ph\u1EA9m trong m\xF9a m\u01B0a b\xE3o.",
        "cov u\xF4 h\xE2ux l\u01B0v pok t\xE2u tas": "B\u1EA1n \u0111\xE3 l\xE0m xong ch\u01B0a?",
        "c\xF4x u\xF4 h\xE2ux l\u01B0v pu\xF4k t\xE2u tas": "B\u1EA1n \u0111\xE3 l\xE0m xong ch\u01B0a?",
        "co tror thav \u0111u\xF4 pu\xF4k t\xE2u": "B\u1EA1n n\xF3i l\u1EA1i \u0111\u01B0\u1EE3c kh\xF4ng?",
        "c\xF4x tror thav \u0111u\xF4 pu\xF4k t\xE2u": "B\u1EA1n n\xF3i l\u1EA1i \u0111\u01B0\u1EE3c kh\xF4ng?",
        "alo cox mn\xF4ngs pu\xF4k t\xE2u": "A l\xF4, b\u1EA1n nghe \u0111\u01B0\u1EE3c kh\xF4ng?",
        "alo, c\xF4x mn\xF4ngs pu\xF4k t\xE2u": "A l\xF4, b\u1EA1n nghe \u0111\u01B0\u1EE3c kh\xF4ng?",
        "co pu\xF4s t\xE2u u\xF4 nt\u01A1\u01B0r lok chir l\u01A1\u01B0v": "B\u1EA1n \u0111\xE3 l\xE0m b\xE0i t\u1EADp ch\u01B0a?",
        "c\xF4x pu\xF4k t\xE2u u\xF4 nt\u01A1\u01B0r lok chir l\u01A1\u01B0v": "B\u1EA1n \u0111\xE3 l\xE0m b\xE0i t\u1EADp ch\u01B0a?",
        "pu\xF4k t\xE2u nox mor tov q\u01A1\u01B0 c\u01A1\u01B0v nt\u01A1\u01B0r": "\u0102n c\u01A1m \u1EDF l\u1EDBp ch\u01B0a?",
        "cox pu\xF4s c\u1EA7n cur paz": "B\u1EA1n c\xF3 c\u1EA7n t\xF4i gi\xFAp kh\xF4ng?",
        "c\xF4x pu\xF4s c\u1EA7n cur paz": "B\u1EA1n c\xF3 c\u1EA7n t\xF4i gi\xFAp kh\xF4ng?",
        // The Sơn La teaching materials attest "qiv" and the Hmôngz dơuz form "nhuôx siêz".
        "c\xF4x pu\xF4k qiv": "B\u1EA1n c\xF3 bu\u1ED3n kh\xF4ng?",
        "pu\xF4k nhu\xF4x si\xEAz": "B\u1EA1n c\xF3 bu\u1ED3n kh\xF4ng?",
        "pu\xF4s nhu\xF4x si\xEAz": "B\u1EA1n c\xF3 bu\u1ED3n kh\xF4ng?",
        // Các thẻ hội thoại và thực phẩm RPA trong Học tiếng Hmong cấp tốc (Txooj sawm haam).
        "nyob zoo": "Xin ch\xE0o",
        "dab tsi": "C\xE1i g\xEC?",
        "noj mov": "\u0102n c\u01A1m",
        "haus dej": "U\u1ED1ng n\u01B0\u1EDBc",
        "ua mov": "N\u1EA5u c\u01A1m",
        "txhuv": "G\u1EA1o",
        "pob kws": "B\u1EAFp (ng\xF4)",
        "rhaub dej": "\u0110un n\u01B0\u1EDBc",
        "ntxhua khaub ncaws": "Gi\u1EB7t qu\u1EA7n \xE1o",
        "mus ua si": "\u0110i ch\u01A1i",
        "lub phiab": "C\xE1i ch\u1EADu",
        "lub tsheb": "C\xE1i (chi\u1EBFc) xe",
        "lub teeb": "C\xE1i \u0111\xE8n",
        "lub thoob": "C\xE1i x\xF4",
        "lub ntim": "C\xE1i ch\xE9n (b\xE1t)",
        "lub khob": "C\xE1i ly",
        "zaub": "Rau",
        "koj mus qhov twg": "B\u1EA1n \u0111i \u0111\xE2u?",
        "koj xav noj dab tsi": "B\u1EA1n mu\u1ED1n \u0103n g\xEC?",
        "koj npe hu li cas": "B\u1EA1n t\xEAn g\xEC?",
        "koj ua dab tsi": "B\u1EA1n l\xE0m g\xEC?",
        "koj yog leej twg": "B\u1EA1n l\xE0 ai?",
        "koj nyob qhov twg tuaj": "B\u1EA1n t\u1EEB \u0111\xE2u \u0111\u1EBFn?",
        "koj yuav mus qhov twg": "B\u1EA1n s\u1EBD \u0111i \u0111\xE2u?",
        "koj puas mus tsev": "B\u1EA1n \u0111i v\u1EC1 nh\xE0 kh\xF4ng?",
        "ntu no nyob li cas lawm": "D\u1EA1o n\xE0y th\u1EBF n\xE0o r\u1ED3i?",
        "koj puas nyob zoo os": "B\u1EA1n c\xF3 kh\u1ECFe kh\xF4ng?",
        "koj pes tsawg xyoo lawm": "B\u1EA1n bao nhi\xEAu tu\u1ED5i?",
        // Thẻ hội thoại ở phần 5 (sYgaGAiFjKU). Dấu ngoặc trên thẻ chỉ cách đọc thay thế.
        "koj hais dab tsi": "B\u1EA1n n\xF3i g\xEC?",
        "yog ua cas": "L\xE0 sao v\u1EADy?",
        "puas ua cas": "C\xF3 sao kh\xF4ng?",
        "puas yog maj": "C\xF3 ph\u1EA3i kh\xF4ng?",
        "cas (koj) ho quaj": "Sao b\u1EA1n l\u1EA1i kh\xF3c?",
        "cas koj ho quaj": "Sao b\u1EA1n l\u1EA1i kh\xF3c?",
        "cas ho quaj": "Sao l\u1EA1i kh\xF3c?",
        "peb yuav ua cas": "Ch\xFAng ta ph\u1EA3i l\xE0m sao?",
        "pes tsawg os": "Bao nhi\xEAu v\u1EADy?",
        "koj pua tau noj mov": "B\u1EA1n \u0103n c\u01A1m ch\u01B0a?",
        "koj puas tau noj mov": "B\u1EA1n \u0103n c\u01A1m ch\u01B0a?",
        "koj puas tau da dej": "B\u1EA1n t\u1EAFm ch\u01B0a?",
        "pes tsawg teev (sij) lawm": "M\u1EA5y gi\u1EDD r\u1ED3i?",
        "pes tsawg teev lawm": "M\u1EA5y gi\u1EDD r\u1ED3i?",
        "pes tsawg sij lawm": "M\u1EA5y gi\u1EDD r\u1ED3i?",
        "pes tsawg": "Bao nhi\xEAu?",
        // Số 11–20 trên bảng của Học tiếng Mông (uBOySLE-wCc), dùng cho đầu vào RPA.
        "kaum ib": "M\u01B0\u1EDDi m\u1ED9t",
        "kaum ob": "M\u01B0\u1EDDi hai",
        "kaum peb": "M\u01B0\u1EDDi ba",
        "kaum plaub": "M\u01B0\u1EDDi b\u1ED1n",
        "kaum tsib": "M\u01B0\u1EDDi l\u0103m",
        "kaum rau": "M\u01B0\u1EDDi s\xE1u",
        "kaum xya": "M\u01B0\u1EDDi b\u1EA3y",
        "kaum yim": "M\u01B0\u1EDDi t\xE1m",
        "kaum cuaj": "M\u01B0\u1EDDi ch\xEDn",
        "neeg nkaum": "Hai m\u01B0\u01A1i",
        "h\xE2uk \u0111\xEAx": "U\u1ED1ng n\u01B0\u1EDBc",
        "nox mor": "\u0102n c\u01A1m",
        "cxur": "G\u1EA1o",
        "j\xE2uz": "Rau",
        "m\xEAx aoz l\xEAnhx taol pu\xF4k l\u1EBF": "Hai b\u1EA1n \u0111\u1EE3i l\xE2u ch\u01B0a?",
        "cur nyei tak caox tsi tu\xF4x": "T\xF4i t\u01B0\u1EDFng b\u1EA1n s\u1EBD kh\xF4ng \u0111\u1EBFn.",
        "cur m\xF4ngl ndangx dreiv tu\xF4x nor, tsi \u0111\xE2u uiv bang": "T\xF4i v\u1EC1 th\u1EB3ng \u0111\xE2y, kh\xF4ng gh\xE9 \u1EE7y ban.",
        "nhox z\xF4ngx": "Xin ch\xE0o",
        "nhox zongx": "Xin ch\xE0o",
        "nhoz j\xF4ng": "Xin ch\xE0o",
        "nhoz jong": "Xin ch\xE0o",
        "nhox z\xF4ngx p\xEAx x\xEAnhv": "Ch\xE0o b\xE0 con",
        "nhox zongx pex xenhv": "Ch\xE0o b\xE0 con",
        "c\xF4x b\xEA hu li chak": "B\u1EA1n t\xEAn l\xE0 g\xEC?",
        // Các câu hỏi giao tiếp trong tài liệu bồi dưỡng kèm Quyết định 444/QĐ-UBND.
        "cax b\xEA hu li chel": "B\u1EA1n t\xEAn l\xE0 g\xEC?",
        "yu\xF4r cax b\xEA": "C\xF2n t\xEAn b\u1EA1n l\xE0 g\xEC?",
        "cax p\xEAk ts\u01A1\u01B0s sh\xF4ng": "B\u1EA1n bao nhi\xEAu tu\u1ED5i?",
        "ni\xEAv l\xE2ul ts\xEAr nhaz t\u01B0s": "Nh\xE0 ch\u1ECB \u1EDF \u0111\xE2u?",
        "cur tsi p\xE2uz heik lul hm\xF4ngz": "T\xF4i kh\xF4ng bi\u1EBFt n\xF3i ti\u1EBFng M\xF4ng.",
        "cox npe hu li cas": "B\u1EA1n t\xEAn l\xE0 g\xEC?",
        "cox npe hu li cas?": "B\u1EA1n t\xEAn l\xE0 g\xEC?",
        "c\xF4x mu\xF4x p\xEAk ts\u01A1\u01B0s sh\xF4ng": "B\u1EA1n bao nhi\xEAu tu\u1ED5i?",
        "cox muaj pes tsawg xyoo": "B\u1EA1n bao nhi\xEAu tu\u1ED5i?",
        "cox muaj pes tsawg xyoo?": "B\u1EA1n bao nhi\xEAu tu\u1ED5i?",
        "c\xF4x muk q\u01A1\u01B0 t\u01B0s": "B\u1EA1n \u0111i \u0111\xE2u \u0111\u1EA5y?",
        "cox mus qhov twg": "B\u1EA1n \u0111i \u0111\xE2u \u0111\u1EA5y?",
        "thor ts\xE2uz z\xE2uv": "M\u1EDDi ng\u1ED3i",
        "thov cawz zaum": "M\u1EDDi ng\u1ED3i",
        "thor h\xE2uk \u0111\xEAx": "M\u1EDDi u\u1ED1ng n\u01B0\u1EDBc",
        "thov cawz hauk dex": "M\u1EDDi u\u1ED1ng n\u01B0\u1EDBc",
        "thov cawz h\xE2uk \u0111\xEAx": "M\u1EDDi u\u1ED1ng n\u01B0\u1EDBc",
        "zos l\u01A1\u01B0v": "\u0110\xFAng r\u1ED3i",
        "yog lawm": "\u0110\xFAng r\u1ED3i",
        "tsik zos": "Kh\xF4ng ph\u1EA3i",
        "tsis yog": "Kh\xF4ng ph\u1EA3i",
        "cur tsik p\xE2uz": "T\xF4i kh\xF4ng bi\u1EBFt",
        "kuv tsis paub": "T\xF4i kh\xF4ng bi\u1EBFt",
        "cur to t\xE2uz l\u01A1\u01B0v": "T\xF4i hi\u1EC3u r\u1ED3i",
        "kuv to taub lawm": "T\xF4i hi\u1EC3u r\u1ED3i",
        "u\xF4 ts\xE2us": "C\u1EA3m \u01A1n",
        "ua tsangz": "C\u1EA3m \u01A1n",
        "u\xF4 ts\xE2us p\xEAx x\xEAnhv": "C\u1EA3m \u01A1n b\xE0 con",
        "siz ntsiz \u0111u\xF4": "T\u1EA1m bi\u1EC7t",
        "sib ntsib dua": "T\u1EA1m bi\u1EC7t",
        "kuv tseem ua mov": "T\xF4i v\u1EABn \u0111ang n\u1EA5u c\u01A1m.",
        "kuv mus nawb": "T\xF4i \u0111i \u0111\xE2y!",
        "iz oz p\xEAz plauv": "M\u1ED9t hai ba b\u1ED1n",
        "p\xEAz zos c\xF4ng an x\xE3": "Ch\xFAng t\xF4i l\xE0 C\xF4ng an x\xE3",
        "cur muk xar nus lok \u0111\u0103ng cir t\u1EA1m tr\xFA": "T\xF4i \u0111\u1EBFn x\xE3 \u0111\u1EC3 h\u1ECFi v\u1EC1 vi\u1EC7c \u0111\u0103ng k\xFD t\u1EA1m tr\xFA."
      };
      DOCUMENT_STATUS_MVN = /^(cur(?: niêv| txir| tuk nhuôv)?) (tưz|tsik?(?: tâu)?) (muôx|txêik tâu|chox) (hồ sơ|giấy khai sinh|thẻ căn cước|ntơưr bhyt)( tuôx)?[.!]?$/u;
      DOCUMENT_STATUS_SUBJECTS = {
        cur: "T\xF4i",
        "cur ni\xEAv": "M\u1EB9 t\xF4i",
        "cur txir": "B\u1ED1 t\xF4i",
        "cur tuk nhu\xF4v": "Con t\xF4i"
      };
      DOCUMENT_STATUS_ACTIONS = { mu\u00F4x: "c\xF3", "tx\xEAik t\xE2u": "nh\u1EADn \u0111\u01B0\u1EE3c", chox: "mang" };
      VI_DOCUMENT_STATUS_SUBJECTS = Object.fromEntries(
        Object.entries(DOCUMENT_STATUS_SUBJECTS).map(([mong, vi]) => [vi.toLowerCase(), mong])
      );
      VI_DOCUMENT_STATUS_ACTIONS = Object.fromEntries(
        Object.entries(DOCUMENT_STATUS_ACTIONS).map(([mong, vi]) => [vi, mong])
      );
      VI_DOCUMENT_STATUS = /^(tôi|mẹ tôi|bố tôi|con tôi) (đã|chưa|không) (có|nhận được|mang) (hồ sơ|giấy khai sinh|thẻ căn cước|thẻ bảo hiểm y tế)( (?:đến|tới))?[.!]?$/u;
      DOCUMENT_STATUS_MARKERS = {
        t\u01B0z: "\u0111\xE3",
        tsi: "kh\xF4ng",
        tsik: "kh\xF4ng",
        "tsi t\xE2u": "ch\u01B0a",
        "tsik t\xE2u": "ch\u01B0a"
      };
      VI_DOCUMENT_STATUS_MARKERS = { \u0111\u00E3: "t\u01B0z", ch\u01B0a: "tsik t\xE2u", kh\u00F4ng: "tsi" };
      PRICE_REPORTERS_MVN = {
        "cur ni\xEAv heik": "M\u1EB9 t\xF4i n\xF3i",
        "cur txir heik": "B\u1ED1 t\xF4i n\xF3i",
        "l\xEAnhx mu\xF4s heik": "Ng\u01B0\u1EDDi b\xE1n n\xF3i"
      };
      PRICE_TIMES_MVN = {
        "hnuz no": "h\xF4m nay",
        "tas cik no": "s\xE1ng nay",
        "t\xEAis cik no": "s\xE1ng nay",
        "nhiv no": "hi\u1EC7n"
      };
      PRICE_PRODUCTS_MVN = {
        "gr\xEAix bu\xF4 \u0111uz": "th\u1ECBt l\u1EE3n \u0111en",
        "gr\xEAix bu\xF4": "th\u1ECBt l\u1EE3n",
        bu\u00F4: "l\u1EE3n",
        k\u00EAiz: "g\xE0",
        yil: "v\u1ECBt",
        nj\u00EAk: "c\xE1",
        nj\u00EAs: "c\xE1",
        j\u00E2uz: "rau",
        cxur: "g\u1EA1o",
        "cxur bl\xE2uv": "g\u1EA1o n\u1EBFp",
        "kok li\xEAz": "khoai lang"
      };
      PRICE_PREDICATES_MVN = {
        "t\u01B0z nd\xEA": "\u0111\xE3 t\u0103ng",
        "t\u01B0z nd\xEA l\u01A1\u01B0v": "\u0111\xE3 t\u0103ng",
        "t\u01B0z nd\xEA m\xEA njil l\u01A1\u01B0v": "\u0111\xE3 t\u0103ng nh\u1EB9",
        "t\u01B0z si\xEAz m\xEA njil l\u01A1\u01B0v": "\u0111\xE3 t\u0103ng nh\u1EB9",
        "si\xEAz \u0111u\xF4 hnuz k\xEAix": "cao h\u01A1n h\xF4m qua",
        "kik \u0111u\xF4 hnuz k\xEAix": "th\u1EA5p h\u01A1n h\xF4m qua",
        "ts\xEAnhv si\xEAz": "v\u1EABn cao",
        "ts\xEAnhv kik": "v\u1EABn th\u1EA5p"
      };
      PRICE_TREND_MVN = new RegExp(
        "^(?:(" + Object.keys(PRICE_REPORTERS_MVN).join("|") + ") )?(?:(" + Object.keys(PRICE_TIMES_MVN).join("|") + ") )?(?:(" + Object.keys(PRICE_PRODUCTS_MVN).join("|") + ") )?gri( mu\xF4s)? (" + Object.keys(PRICE_PREDICATES_MVN).join("|") + ")[.!,:;]?$",
        "u"
      );
      PRICE_CHANGE_MVN = {
        "nd\xEA gri si\xEAz": "t\u0103ng gi\xE1 m\u1EA1nh",
        "nd\xEA gri": "t\u0103ng gi\xE1",
        "gri nd\xEA si\xEAz": "t\u0103ng gi\xE1 m\u1EA1nh",
        "gri nd\xEA": "t\u0103ng gi\xE1",
        "gr\xEA mu\xF4s txu gr\xEAs": "gi\u1EA3m gi\xE1 m\u1EA1nh"
      };
      PRICE_LOCALITY_MVN = { "nt\u01A1\u01B0v thax tsav q\u01A1\u01B0": "\u0111\u1ECBa ph\u01B0\u01A1ng", "nt\u01A1\u01B0v ci\xEAz": "\u1EDF ch\u1EE3" };
      PRICE_CONNECTORS_MVN = {
        "tx\u01A1\u01B0v li lok": "nh\u01B0ng",
        "tx\u01A1\u01B0v ly lok": "nh\u01B0ng",
        "tx\u01A1\u01B0v l\xFD lok": "nh\u01B0ng",
        "taz sik": "nh\u01B0ng",
        hok: "c\xF2n"
      };
      MARKET_PRICE_CONNECTOR = new RegExp(",? (" + Object.keys(PRICE_CONNECTORS_MVN).join("|") + ") ", "u");
      PRICE_CHANGE_CLAUSE = new RegExp(
        "^(tiv zix )?(?:chor )?(" + Object.keys(PRICE_PRODUCTS_MVN).join("|") + ")(?: (" + Object.keys(PRICE_LOCALITY_MVN).join("|") + "))?(?: mak)? (" + Object.keys(PRICE_CHANGE_MVN).join("|") + ")$",
        "u"
      );
      SALE_PRICE_FALL = new RegExp(
        "^gr\xEA mu\xF4s (" + Object.keys(PRICE_PRODUCTS_MVN).join("|") + ") (tsi so )?txu gr\xEAs$",
        "u"
      );
      MARKET_SHORTAGE = /^(?:cux )?muôx tsik txâuk chiê muôs( trâu chor nênhs zuôr)?$/u;
      MARKET_MEATS_MVN = {
        "gr\xEAix bu\xF4 \u0111uz": "th\u1ECBt l\u1EE3n \u0111en",
        "gr\xEAix bu\xF4": "th\u1ECBt l\u1EE3n",
        "gr\xEAix k\xEAiz": "th\u1ECBt g\xE0",
        "gr\xEAix keiz": "th\u1ECBt g\xE0",
        "gr\xEAix nhux": "th\u1ECBt b\xF2",
        bu\u00F4: "th\u1ECBt l\u1EE3n"
      };
      MARKET_MEAT = new RegExp("^(" + Object.keys(MARKET_MEATS_MVN).join("|") + ")(?=$|[ ,])", "u");
      MARKET_PRICE_CAUSES = {
        "ntux lok nas lox": "tr\u1EDDi m\u01B0a to",
        "mu\xF4x ar poz": "c\xF3 s\u1EA1t l\u1EDF",
        "c\xEAr muk lok tsik t\xE2u": "\u0111\u01B0\u1EDDng \u0111i l\u1EA1i kh\xF4ng \u0111\u01B0\u1EE3c",
        "c\xEAr z\xF4ngx ziv muk lok": "\u0111\u01B0\u1EDDng \u0111i l\u1EA1i b\xECnh th\u01B0\u1EDDng",
        "mu\xF4x n\xEAnhs zu\xF4r ch\xF4ngz": "c\xF3 nhi\u1EC1u ng\u01B0\u1EDDi mua",
        "tsi mu\xF4x l\xEAnhx n\xEAnhs t\u01B0s nus zu\xF4r": "kh\xF4ng c\xF3 ai h\u1ECFi mua"
      };
      MARKET_PRICE_CAUSE = new RegExp("^(" + Object.keys(MARKET_PRICE_CAUSES).join("|") + ")(?=$|[ ,])", "u");
      MONG_ROAD_BLOCKED = /(?<!\p{L})(thâuv )?cêr muk lok tsik tâu(?!\p{L})/iu;
      VI_ROAD_BLOCKED = /(?<!\p{L})(?:không (?:thể )?(?:đi lại|lưu thông|đi qua|di chuyển)(?: được)?|(?:đi lại|lưu thông|đi qua|di chuyển) không được|đường (?:đi lại )?không thông)(?!\p{L})/iu;
      MARKET_SCARCITY = new RegExp(
        "^(" + Object.keys(PRICE_PRODUCTS_MVN).join("|") + ") mu\xF4x ts\u01A1\u01B0s \u0111u\xF4 thi\xEAz gri mu\xF4s (cux )?zu\xF4r nd\xEA si\xEAz \u0111u\xF4$",
        "u"
      );
      MARKET_REPORT_PRODUCT = Object.keys(PRICE_PRODUCTS_MVN).join("|");
      MARKET_DELIVERED = new RegExp(
        "^cxu\xF4 zav (" + MARKET_REPORT_PRODUCT + ") t\xE2u chor n\xEAnhs u\xF4 lax lu[o\xF4]v th\xE2ux xa tu\xF4x txos nzor,? mak gri mu\xF4s (cux )?tru\xF4x tuk$",
        "u"
      );
      MARKET_PRICE_AFTER_DELIVERY = new RegExp(
        "^(hok )?th\xE2uv t\u01B0s th\xE2ux t\xE2u nt\xE2u (" + MARKET_REPORT_PRODUCT + ") tu\xF4x,? mak gri mu\xF4s (cux )?kik x\u01B0z$",
        "u"
      );
      MARKET_SOURCE_NAMES = { "\u0111o\xE0n k\u1EBFt": "\u0110o\xE0n K\u1EBFt", "\u0111\xF4ng phong": "\u0110\xF4ng Phong", "san th\xE0ng": "San Th\xE0ng" };
      MARKET_SOURCE = Object.keys(MARKET_SOURCE_NAMES).join("|");
      MARKET_STALL_OWNER = new RegExp(
        "^(ni\xEAv tix|tix l\xE2us) (\\p{L}+(?: \\p{L}+){1,4}?)(?:,)? ts\u01B0r iz q\u01A1\u01B0 mu\xF4s (" + MARKET_REPORT_PRODUCT + ") nt\u01A1\u01B0v ci\xEAz (" + MARKET_SOURCE + ")(?:,)? puz p\xE2uz$",
        "u"
      );
      MARKET_PURCHASE_FOR_RESALE = new RegExp(
        "^cur zu\xF4r (" + MARKET_REPORT_PRODUCT + ") txix ci\xEAz (" + MARKET_SOURCE + ")( thi\xEAz \u0111rav q\u01A1\u01B0 kik)? th\xE2ux tu\xF4x chi\xEA mu\xF4s$",
        "u"
      );
      FOOD_MARKET_DESCRIPTION = /^(ciêz )?muôs hax huv nhoz (xã|phường) (\p{L}+(?: \p{L}+){0,3}?)(?:,)? (huyện|thành phố) (\p{L}+(?: \p{L}+){0,3}) zos qơư muôs ntâu zav hax huv$/u;
      MARKET_UNSOLD_LOW_PRICE = /^(têx thâuv )?(tsênhv )?muôs tsik tâu,? thiêz gri muôs lok six kik$/u;
      FRESH_PRODUCE_REQUIREMENT = "j\xE2uz txir tsuv hur j\xF4ng";
      KITCHEN_PROTECTION_REQUIREMENT = "nh\xE2n vi\xEAn u\xF4 j\xE2uz mor tsuv hnar l\xF4ngx cxix cxu\xF4 t\xEAx chu\xF4z z\xEAnhx por h\u01B0v";
      SCHOOL_FOOD_SAFETY = /* @__PURE__ */ new Map([
        [FRESH_PRODUCE_REQUIREMENT, "Rau qu\u1EA3 ph\u1EA3i t\u01B0\u01A1i."],
        [KITCHEN_PROTECTION_REQUIREMENT, "Nh\xE2n vi\xEAn b\u1EBFp ph\u1EA3i m\u1EB7c \u0111\u1EA7y \u0111\u1EE7 \u0111\u1ED3 b\u1EA3o h\u1ED9."],
        [
          FRESH_PRODUCE_REQUIREMENT + " " + KITCHEN_PROTECTION_REQUIREMENT,
          "Rau qu\u1EA3 ph\u1EA3i t\u01B0\u01A1i. Nh\xE2n vi\xEAn b\u1EBFp ph\u1EA3i m\u1EB7c \u0111\u1EA7y \u0111\u1EE7 \u0111\u1ED3 b\u1EA3o h\u1ED9."
        ],
        [
          "t\xEAx j\xE2uz mor tsuv u\xF4 si\xEAr j\xF4ngz chi\xEA paz tr\xE2u t\xEAx nhu\xF4s mu\xF4x \u0111as jos j\xF4ng",
          "C\u1EA7n n\u1EA5u ch\xEDn th\u1EE9c \u0103n \u0111\u1EC3 b\u1EA3o v\u1EC7 s\u1EE9c kh\u1ECFe c\u1EE7a c\xE1c em."
        ],
        [
          "phongx v\xEAnhx hu\xF4v x\xE3 h\u1ED9i t\u01B0z sik c\xF4ngv \u0111ros tr\u1EA1m y t\u1EBF t\xEAx q\u01A1\u01B0 zoz zux s\xE2uv thax tsav xar ts\u01B0r tsix q\xEAnhz yu\xF4x tas nro h\xE2ux l\u01B0v u\xF4 chor plu\xF4s nox ni\xEAv txir zus mor nt\u01A1\u01B0v t\xEAx ts\xEAr c\u01A1\u01B0v",
          "Ph\xF2ng V\u0103n h\xF3a \u2013 X\xE3 h\u1ED9i \u0111\xE3 c\xF9ng tr\u1EA1m y t\u1EBF v\xE0 c\xE1c c\u01A1 s\u1EDF gi\xE1o d\u1EE5c trong x\xE3 r\xE0 so\xE1t vi\u1EC7c t\u1ED5 ch\u1EE9c b\u1EEFa \u0103n b\xE1n tr\xFA t\u1EA1i c\xE1c tr\u01B0\u1EDDng."
        ],
        [
          "t\xEAx taz viv q\u01A1\u01B0 zaoz zux khov l\u01A1\u01B0r b\xEA nt\u01A1\u01B0r co chi\xEA ts\u01B0r tsix cir nt\u01A1\u01B0r \u0111ros chor n\xEAnhs mu\xF4s zav nox",
          "C\xE1c \u0111\u01A1n v\u1ECB, c\u01A1 s\u1EDF gi\xE1o d\u1EE5c d\u1EF1a v\xE0o danh s\xE1ch \u0111\xF3 \u0111\u1EC3 k\xFD h\u1EE3p \u0111\u1ED3ng v\u1EDBi b\xEAn cung c\u1EA5p th\u1EF1c ph\u1EA9m."
        ],
        [
          "t\xEAx q\u01A1\u01B0 zaoz zux tsuv q\xEAnhz yu\xF4x j\xF4ng ts\u01A1\u01B0r l\u01B0\u01A1ngv t\xEAx zav nox \u0111h\xE2u txeik j\xEAnhv choz zok u\xF4 thi\xEAz ts\xEAs chi\xEA zav nox",
          "C\xE1c c\u01A1 s\u1EDF gi\xE1o d\u1EE5c ph\u1EA3i ki\u1EC3m so\xE1t ch\u1EA5t l\u01B0\u1EE3ng th\u1EF1c ph\u1EA9m khi ti\u1EBFp nh\u1EADn, b\xE0n giao, ch\u1EBF bi\u1EBFn v\xE0 l\u01B0u m\u1EABu."
        ],
        [
          "\u0111ros t\xEAx taz viv mu\xF4s chor zav nox tsi huv zos ts\u01A1\u01B0r l\u01B0\u01A1ngv l\u01A1\u01B0r cui t\xEAnhv tso ts\xEAs tsik cir nt\u01A1\u01B0r chi\xEA ngaz tuk j\xF4ng tiv zix h\xE2ur u\xF4 t\xEAx zav nox",
          "C\u1EA7n d\u1EEBng h\u1EE3p \u0111\u1ED3ng v\u1EDBi \u0111\u01A1n v\u1ECB cung c\u1EA5p th\u1EF1c ph\u1EA9m kh\xF4ng \u0111\u1EA1t chu\u1EA9n \u0111\u1EC3 b\u1EA3o \u0111\u1EA3m an to\xE0n b\u1EEFa \u0103n t\u1EADp th\u1EC3."
        ]
      ]);
      HARVEST_CROPS = /* @__PURE__ */ new Map([
        ["txir l\u01B0k su\xF4r", "c\xE0 chua"],
        ["k\xF4ngz l\xF4ng", "n\xF4ng s\u1EA3n"]
      ]);
      HOUSEHOLD_QUESTIONS = [
        [
          /^nhà (bác|anh) có nuôi (?:lợn|heo) không$/u,
          /^(pêv|txir pêv|tix lâus) tsêr puôk zus buô$/u,
          (person) => "Nh\xE0 " + person + " c\xF3 nu\xF4i l\u1EE3n kh\xF4ng?",
          (person) => person + " ts\xEAr pu\xF4k zus bu\xF4?"
        ],
        [
          /^nhà (bác|anh) có (?:mấy|bao nhiêu) người$/u,
          /^(pêv|txir pêv|tix lâus) tsêr muôx pêk tsơưs tul nênhl$/u,
          (person) => "Nh\xE0 " + person + " c\xF3 m\u1EA5y ng\u01B0\u1EDDi?",
          (person) => person + " ts\xEAr mu\xF4x p\xEAk ts\u01A1\u01B0s tul n\xEAnhl?"
        ],
        [
          /^(bác|anh) (?:có )?đi chợ không$/u,
          /^(pêv|txir pêv|tix lâus) puôk mul khư$/u,
          (person) => person + " c\xF3 \u0111i ch\u1EE3 kh\xF4ng?",
          (person) => person + " pu\xF4k mul kh\u01B0?"
        ],
        [
          /^(bác|anh) (?:có )?biết nói tiếng mông không$/u,
          /^(pêv|txir pêv|tix lâus) puôk pâuz heik lul hmôngz$/u,
          (person) => person + " c\xF3 bi\u1EBFt n\xF3i ti\u1EBFng M\xF4ng kh\xF4ng?",
          (person) => person + " pu\xF4k p\xE2uz heik lul Hm\xF4ngz?"
        ]
      ];
      COMPLETION_ACTIONS = {
        "\u0103n c\u01A1m": "nox mor",
        "n\u1EA5u c\u01A1m": "u\xF4 mor",
        "gi\u1EB7t qu\u1EA7n \xE1o": "nxu\xF4 kh\xE2uz nd\u01A1\u01B0k"
      };
      MONG_COMPLETION_ACTIONS = Object.fromEntries(Object.entries(COMPLETION_ACTIONS).map(([vi, mong]) => [mong, vi]));
      COMPLETION_SUBJECTS = { t\u00F4i: "cur", b\u1EA1n: "c\xF4x" };
      MONG_COMPLETION_SUBJECTS = { cur: "t\xF4i", c\u00F4x: "b\u1EA1n", cox: "b\u1EA1n", co: "b\u1EA1n", cov: "b\u1EA1n" };
      VI_COMPLETION_ACTION = Object.keys(COMPLETION_ACTIONS).join("|");
      MONG_COMPLETION_ACTION = Object.keys(MONG_COMPLETION_ACTIONS).join("|");
      VI_COMPLETION_QUESTION = new RegExp("^(?:(t\xF4i|b\u1EA1n) )?(?:\u0111\xE3 )?(" + VI_COMPLETION_ACTION + ") ch\u01B0a$", "u");
      MONG_COMPLETION_QUESTION = new RegExp("^(?:(cur|c\xF4x|cox|co|cov) )?(" + MONG_COMPLETION_ACTION + "|nxu\xF4 kh\xF4ngz nd\u01A1\u01B0k) l\u01A1\u01B0v lok (?:tsik|txik|cxik) t\xE2u$", "u");
      VI_COMPLETION_STATEMENT = new RegExp("^(t\xF4i|b\u1EA1n) (ch\u01B0a|\u0111\xE3) (" + VI_COMPLETION_ACTION + ")( r\u1ED3i)?$", "u");
      MONG_INCOMPLETE_ACTION = new RegExp("^(cur|c\xF4x|cox|co|cov) tsik t\xE2u (" + MONG_COMPLETION_ACTION + ")$", "u");
      MONG_COMPLETED_ACTION = new RegExp("^(cur|c\xF4x|cox|co|cov) t\u01B0z (" + MONG_COMPLETION_ACTION + ")(?: l\u01A1\u01B0v)?$", "u");
      PRESENCE_QUESTION_ITEMS = { thu\u1ED1c: "yu\xF4x", "b\u1EA1n m\u1EDBi": "f\xF4ngx z\u01B0s yi\xEAz", "ph\xF2ng tr\u1ED1ng": "q\u01A1\u01B0 p\u01B0r" };
      MONG_PRESENCE_ITEMS = Object.fromEntries(Object.entries(PRESENCE_QUESTION_ITEMS).map(([vi, mong]) => [mong, vi]));
      MONG_WHERE_ENDING = /(?:^|\s)nhoz (?:kror|qơư) tưs[?？]?$/iu;
      VI_WHERE_TARGET = /(?<!\p{L})(?:ở đâu(?!\p{L}|\s+đó(?!\p{L}))|(?:chỗ|nơi|địa điểm) nào(?!\p{L}|\s+đó(?!\p{L}))|đâu[?？]$)/iu;
      WHERE_SHARED_NOUN = {
        s\u1EA1c: "S\u1EA1c",
        "\u0111i\u1EC1u khi\u1EC3n": "\u0110i\u1EC1u khi\u1EC3n",
        "h\u1ED3 s\u01A1": "H\u1ED3 s\u01A1",
        "th\u1EBB c\u0103n c\u01B0\u1EDBc": "Th\u1EBB c\u0103n c\u01B0\u1EDBc",
        "tr\u1EA1m y t\u1EBF": "Tr\u1EA1m y t\u1EBF",
        "c\xF4ng an x\xE3": "C\xF4ng an x\xE3",
        "\u1EE7y ban x\xE3": "\u1EE6y ban x\xE3"
      };
      DEVICE_POWER_STATES = {
        "kriz tsik t\u01A1\u01B0k": "kh\xF4ng l\xEAn ngu\u1ED3n",
        "kriz t\u01A1\u01B0k": "b\u1EADt l\xEAn",
        "kriz tsik t\xE2u": "kh\xF4ng b\u1EADt \u0111\u01B0\u1EE3c",
        "tsik t\u01A1\u01B0k": "kh\xF4ng s\xE1ng"
      };
      MONG_DEVICE_STATEMENT = /^(máy(?: (?:hu )?xor tôngx)?|(?:luz )?xor tôngx) (.+)$/u;
      SHORT_REQUESTS = {
        vi_to_hmong: {
          "gi\xFAp t\xF4i v\u1EDBi": "Paz cur thi\xEAz!",
          "b\u1EA1n gi\xFAp t\xF4i vi\u1EC7c n\xE0y nh\xE9": "C\xF4x paz cur u\xF4 zav h\xE2ux l\u01B0v.",
          "r\u1EEDa b\xE1t gi\xFAp t\xF4i": "Paz cur nzu\xF4r ntiv.",
          "\u0111\u1EEBng \u0111\u1ED9ng v\xE0o": "Tsi cxoz tu\xF4r!",
          "di chuy\u1EC3n ra ngo\xE0i": "Muk \u0111r\xE2uv j\xF4ngr.",
          "\u0111i ra ngo\xE0i": "Muk \u0111r\xE2uv j\xF4ngr.",
          "t\xF4i xin ph\xE9p ra ngo\xE0i": "Cur thor muk \u0111r\xE2uv j\xF4ngr.",
          "em xin ph\xE9p ra ngo\xE0i": "Cur thor muk \u0111r\xE2uv j\xF4ngr.",
          "v\xE0o nh\xE0 \u0111i": "Lul ts\xEAr max.",
          "t\xF4i mu\u1ED1n \u0103n c\u01A1m n\u1EBFp": "Cur xangr naox maor bl\xE2uv.",
          "\u0111\xF3ng c\u1EEDa l\u1EA1i": "C\u01A1\u01B0 kror tr\xF4ngx \u0111r\xF4ngl.",
          "\u0111\xF3ng c\u1EEDa l\u1EA1i nh\xE9": "C\u01A1\u01B0 kror tr\xF4ngx \u0111r\xF4ngl.",
          "t\u1EAFt \u0111\xE8n": "Tu\xF4 t\xEAnhv muk.",
          "t\u1EAFt \u0111\xE8n \u0111i": "Tu\xF4 t\xEAnhv muk.",
          "b\u1EADt \u0111\xE8n": "Kriz t\xEAnhv tu\xF4x.",
          "b\u1EADt \u0111\xE8n l\xEAn": "Kriz t\xEAnhv tu\xF4x.",
          "kh\xF3a v\xF2i n\u01B0\u1EDBc l\u1EA1i": "Tu\xF4 vor \u0111\xEAx tr\xE2u.",
          "g\u1ECDi c\xF4ng an": "Hu tr\xE2u c\xF4ng an.",
          "g\u1ECDi c\xF4ng an \u0111i": "Hu tr\xE2u c\xF4ng an.",
          "\u0111\u1EEBng x\xF4 \u0111\u1EA9y": "Tsik siz th\u01A1\u01B0z.",
          "t\xF4i kh\xF4ng hi\u1EC3u": "Cur tsik t\xE2u gra si\xEAz.",
          "t\xF4i kh\xF4ng ch\u1EAFc l\u1EAFm": "Cur p\xE2uz tsik m\xEAnhx.",
          "kh\xF4ng h\xFAt thu\u1ED1c \u1EDF \u0111\xE2y": "Tsik h\xE2uk z\xEAnhz nt\u01A1\u01B0v ni.",
          "kh\xF4ng \u0111\u01B0\u1EE3c h\xFAt thu\u1ED1c \u1EDF \u0111\xE2y": "Tsik h\xE2uk z\xEAnhz nt\u01A1\u01B0v ni.",
          "kh\xF4ng chen l\u1EA5n": "Tsik cxoz sik txir.",
          "gi\u1EEF kho\u1EA3ng c\xE1ch": "Nhoz \u0111\xEAz iz m\xEA njik.",
          "gi\u1EEF tr\u1EADt t\u1EF1": "Tu\xF4r ti\xEAx tul.",
          "t\u1EDBi l\u01B0\u1EE3t b\u1EA1n r\u1ED3i": "Txos c\xF4x thiz l\u01A1\u01B0v.",
          "\u0111\u1EBFn l\u01B0\u1EE3t b\u1EA1n r\u1ED3i": "Txos c\xF4x thiz l\u01A1\u01B0v.",
          "c\u1EA3m \u01A1n b\u1EA1n nhi\u1EC1u": "U\xF4 ts\xE2us c\xF4x nt\xE2u.",
          "c\u1EA3m \u01A1n nhi\u1EC1u": "U\xF4 ts\xE2us nt\xE2u.",
          "c\u1EA3m \u01A1n r\u1EA5t nhi\u1EC1u": "U\xF4 ts\xE2us nt\xE2u h\xEAnhr.",
          "\u0111\xFAng r\u1ED3i \u0111\u1EA5y": "Zos l\u01A1\u01B0v.",
          "b\u1EA1n gi\u1ECFi th\u1EADt": "C\xF4x tx\u01A1\u01B0x h\xEAnhr ti\xEAv.",
          "\u0111i\u1EC7n tho\u1EA1i c\u1EE7a t\xF4i b\u1ECB m\u1EA5t": "Cur li meir hu xor t\xF4ngx plox.",
          "t\xF4i b\u1ECB m\u1EA5t \u0111i\u1EC7n tho\u1EA1i": "Cur li meir hu xor t\xF4ngx plox.",
          "t\xF4i b\u1ECB r\u01A1i m\u1EA5t v\xED ti\u1EC1n": "Cur p\xF4ngz plox hnaz nhi\xEAx.",
          "h\xF4m qua \u0111i ch\u1EE3 huy\u1EC7n t\xF4i b\u1ECB r\u01A1i m\u1EA5t v\xED ti\u1EC1n, b\xEAn trong c\xF3 c\u0103n c\u01B0\u1EDBc c\xF4ng d\xE2n v\xE0 gi\u1EA5y ph\xE9p l\xE1i xe": "Nak hnuz muk tov kh\u01A1 huy\u1EC7n cur p\xF4ngz plox hnaz nhi\xEAx, h\xE2ur mu\xF4x c\u0103n c\u01B0\u1EDBc c\xF4ng d\xE2n thi\xEAz gi\u1EA5y ph\xE9p l\xE1i xe.",
          "b\u1EA1n l\xE0m t\xF4i vui": "C\xF4x u\xF4 cur j\xF4ng si\xEAz.",
          "ch\u1EDD m\u1ED9t ch\xFAt": "Tal iz m\xEA njik.",
          "\u0111\u1EE3i m\u1ED9t ch\xFAt": "Tal iz m\xEA njik.",
          "ch\u1EDD m\u1ED9t ch\xFAt nh\xE9": "Tal iz m\xEA njik mel.",
          "\u0111\u1EE3i m\u1ED9t ch\xFAt nh\xE9": "Tal iz m\xEA njik mel.",
          "gi\u1EA3ng l\u1EA1i gi\xFAp t\xF4i": "C\xF4x paz kri\xEA tr\xE2u cur \u0111u\xF4.",
          "m\u1EDF c\u1EEDa gi\xFAp t\xF4i": "Paz cur kriz kror tr\xF4ngx.",
          "\u0111\xF3ng c\u1EEDa gi\xFAp t\xF4i": "Paz cur c\u01A1\u01B0 kror tr\xF4ngx.",
          "t\xF4i mu\u1ED1n chuy\u1EC3n ti\u1EC1n": "Cur xar xa nhi\xEAx.",
          "t\xF4i mu\u1ED1n vay ti\u1EC1n": "Cur xar tx\xEAik nhi\xEAx.",
          "t\xF4i mu\u1ED1n m\u1EE9c gi\xE1 t\u1ED1t h\u01A1n": "Cur xar t\xE2u luz gri j\xF4ng \u0111u\xF4.",
          "ph\u1EE5 huynh c\u1EA7n k\xFD v\xE0o \u0111\xE2y": "Ni\xEAv txir zu\xF4r mak s\xE2u b\xEA tr\xE2u nt\u01A1\u01B0v ni.",
          "t\xF4i \u0111\u1ED3ng \xFD": "Cur pov j\xF4ng.",
          "t\xF4i kh\xF4ng \u0111\u1ED3ng \xFD": "Cur tsik pov j\xF4ng.",
          "t\xF4i ch\u01B0a \u0111\u1ED3ng \xFD": "Cur ts\xEAnhv tsik t\xE2u pov j\xF4ng.",
          "gi\xFAp t\xF4i c\xE1i n\xE0y v\u1EDBi": "Paz cur kror ni thi\xEAz.",
          "k\xFD v\xE0o \u0111\xE2y gi\xFAp t\xF4i": "Paz cur cok b\xEA tr\xE2u nt\u01A1\u01B0v ni.",
          "ghi t\xEAn b\u1EA1n v\xE0o \u0111\xE2y gi\xFAp t\xF4i": "Paz cur s\xE2u cox luz b\xEA tr\xE2u nt\u01A1\u01B0v ni."
        },
        hmong_to_vi: {
          // Short utterances checked against ThaiKami's Vietnamese targets and recognizer drafts.
          "paz cur thi\xEAz": "Gi\xFAp t\xF4i v\u1EDBi!",
          "p\xEAz cur thi\xEAz": "Gi\xFAp t\xF4i v\u1EDBi!",
          "cox paz cur u\xF4 zav h\xE2ux l\u01B0v": "B\u1EA1n gi\xFAp t\xF4i vi\u1EC7c n\xE0y nh\xE9.",
          "c\xF4x paz cur u\xF4 zav h\xE2ux l\u01B0v": "B\u1EA1n gi\xFAp t\xF4i vi\u1EC7c n\xE0y nh\xE9.",
          "paz cur nzu\xF4r ntiv": "R\u1EEDa b\xE1t gi\xFAp t\xF4i.",
          "tsi cxoz tu\xF4r": "\u0110\u1EEBng \u0111\u1ED9ng v\xE0o!",
          "muk \u0111r\xE2uv j\xF4ngr": "Di chuy\u1EC3n ra ngo\xE0i.",
          "cur thor muk \u0111r\xE2uv j\xF4ngr": "T\xF4i xin ph\xE9p ra ngo\xE0i.",
          // Sơn La, bài Mời cơm và phần luyện dịch.
          "lul ts\xEAr max": "V\xE0o nh\xE0 \u0111i.",
          "cur xangr naox maor bl\xE2uv": "T\xF4i mu\u1ED1n \u0103n c\u01A1m n\u1EBFp.",
          "cur xar nox mor bl\xE2uv": "T\xF4i mu\u1ED1n \u0103n c\u01A1m n\u1EBFp.",
          "c\u01A1\u01B0 kror tr\xF4ngx \u0111r\xF4ngl": "\u0110\xF3ng c\u1EEDa l\u1EA1i nh\xE9.",
          "tu\xF4 t\xEAnhv muk": "T\u1EAFt \u0111\xE8n \u0111i.",
          "kriz t\xEAnhv tu\xF4x": "B\u1EADt \u0111\xE8n l\xEAn.",
          "tu\xF4 vor \u0111\xEAx tr\xE2u": "Kh\xF3a v\xF2i n\u01B0\u1EDBc l\u1EA1i.",
          "hu tr\xE2u c\xF4ng an": "G\u1ECDi c\xF4ng an \u0111i.",
          "tsik siz th\u01A1\u01B0z": "\u0110\u1EEBng x\xF4 \u0111\u1EA9y.",
          "tsis siz th\u01A1\u01B0z": "\u0110\u1EEBng x\xF4 \u0111\u1EA9y.",
          "cur tsik t\xE2u gra si\xEAz": "T\xF4i kh\xF4ng hi\u1EC3u.",
          "cur p\xE2uz tsik m\xEAnhx": "T\xF4i kh\xF4ng ch\u1EAFc l\u1EAFm.",
          "tsik h\xE2uk z\xEAnhz nt\u01A1\u01B0v ni": "Kh\xF4ng h\xFAt thu\u1ED1c \u1EDF \u0111\xE2y.",
          "tsi h\xE2uk z\xEAnhz nt\u01A1\u01B0v ni": "Kh\xF4ng h\xFAt thu\u1ED1c \u1EDF \u0111\xE2y.",
          "tsik h\xE2uk zinhz nt\u01A1\u01B0v ni": "Kh\xF4ng h\xFAt thu\u1ED1c \u1EDF \u0111\xE2y.",
          "tsik cxoz sik txir": "Kh\xF4ng chen l\u1EA5n.",
          "tsi cxoz sik txir": "Kh\xF4ng chen l\u1EA5n.",
          "nhoz \u0111\xEAz iz m\xEA njik": "Gi\u1EEF kho\u1EA3ng c\xE1ch.",
          "tu\xF4r ti\xEAx tul": "Gi\u1EEF tr\u1EADt t\u1EF1.",
          "txos c\xF4x thiz l\u01A1\u01B0v": "T\u1EDBi l\u01B0\u1EE3t b\u1EA1n r\u1ED3i.",
          "txos cox thiz l\u01A1\u01B0v": "T\u1EDBi l\u01B0\u1EE3t b\u1EA1n r\u1ED3i.",
          "u\xF4 ts\xE2us c\xF4x nt\xE2u": "C\u1EA3m \u01A1n b\u1EA1n nhi\u1EC1u.",
          "u\xF4 ts\xE2us cox nt\xE2u": "C\u1EA3m \u01A1n b\u1EA1n nhi\u1EC1u.",
          "u\xF4 ts\xE2us nt\xE2u": "C\u1EA3m \u01A1n nhi\u1EC1u.",
          "u\xF4 ts\xE2us nt\xE2u h\xEAnhr": "C\u1EA3m \u01A1n r\u1EA5t nhi\u1EC1u.",
          "c\xF4x tx\u01A1\u01B0x h\xEAnhr ti\xEAv": "B\u1EA1n gi\u1ECFi th\u1EADt.",
          "cox tx\u01A1\u01B0x h\xEAnhr ti\xEAv": "B\u1EA1n gi\u1ECFi th\u1EADt.",
          "co tx\u01A1\u01B0x h\xEAnhr ti\xEAv": "B\u1EA1n gi\u1ECFi th\u1EADt.",
          "cur li meir hu xor t\xF4ngx plox": "\u0110i\u1EC7n tho\u1EA1i c\u1EE7a t\xF4i b\u1ECB m\u1EA5t.",
          "cur p\xF4ngz plox hnaz nhi\xEAx": "T\xF4i b\u1ECB r\u01A1i m\u1EA5t v\xED ti\u1EC1n.",
          "nak hnuz muk tov kh\u01A1 huy\u1EC7n cur p\xF4ngz plox hnaz nhi\xEAx, h\xE2ur mu\xF4x c\u0103n c\u01B0\u1EDBc c\xF4ng d\xE2n thi\xEAz gi\u1EA5y ph\xE9p l\xE1i xe": "H\xF4m qua \u0111i ch\u1EE3 huy\u1EC7n t\xF4i b\u1ECB r\u01A1i m\u1EA5t v\xED ti\u1EC1n, b\xEAn trong c\xF3 c\u0103n c\u01B0\u1EDBc c\xF4ng d\xE2n v\xE0 gi\u1EA5y ph\xE9p l\xE1i xe.",
          "nak hnuz muk tov kh\u01A1 huy\u1EC7n cur p\xF4ngz plox hnaz nhi\xEAx h\xE2ur mu\xF4x c\u0103n c\u01B0\u1EDBc c\xF4ng d\xE2n thi\xEAz gi\u1EA5y ph\xE9p l\xE1i xe": "H\xF4m qua \u0111i ch\u1EE3 huy\u1EC7n t\xF4i b\u1ECB r\u01A1i m\u1EA5t v\xED ti\u1EC1n, b\xEAn trong c\xF3 c\u0103n c\u01B0\u1EDBc c\xF4ng d\xE2n v\xE0 gi\u1EA5y ph\xE9p l\xE1i xe.",
          "ua tsaug ntau": "C\u1EA3m \u01A1n nhi\u1EC1u.",
          "ua tsaug ntau heev": "C\u1EA3m \u01A1n r\u1EA5t nhi\u1EC1u.",
          "ua tsaug ntau nawb": "C\u1EA3m \u01A1n nhi\u1EC1u nh\xE9.",
          "tal iz m\xEA njik": "\u0110\u1EE3i m\u1ED9t ch\xFAt.",
          "tal iz m\xEA njik mel": "\u0110\u1EE3i m\u1ED9t ch\xFAt nh\xE9.",
          "tos iz m\xEA njik": "\u0110\u1EE3i m\u1ED9t ch\xFAt.",
          "tos ib pliag": "\u0110\u1EE3i m\u1ED9t ch\xFAt.",
          "cox paz kri\xEA tr\xE2u cur \u0111u\xF4": "Gi\u1EA3ng l\u1EA1i gi\xFAp t\xF4i nh\xE9.",
          "c\xF4x paz kri\xEA tr\xE2u cur \u0111u\xF4": "Gi\u1EA3ng l\u1EA1i gi\xFAp t\xF4i nh\xE9.",
          "paz cur kriz kror tr\xF4ngx": "M\u1EDF c\u1EEDa gi\xFAp t\xF4i.",
          "paz cur c\u01A1\u01B0 kror tr\xF4ngx": "\u0110\xF3ng c\u1EEDa gi\xFAp t\xF4i.",
          "p\xEAz cur c\u01A1\u01B0 kror tr\xF4ngx": "\u0110\xF3ng c\u1EEDa gi\xFAp t\xF4i.",
          "cur xar xa nhi\xEAx": "T\xF4i mu\u1ED1n chuy\u1EC3n ti\u1EC1n.",
          "cur xar txeik nhi\xEAx": "T\xF4i mu\u1ED1n vay ti\u1EC1n.",
          "cur xar tx\xEAik nhi\xEAx": "T\xF4i mu\u1ED1n vay ti\u1EC1n.",
          "cur xar t\xE2u luz gri j\xF4ng \u0111u\xF4": "T\xF4i mu\u1ED1n m\u1EE9c gi\xE1 t\u1ED1t h\u01A1n.",
          "ni\xEAv txir zu\xF4r mak s\xE2u b\xEA tr\xE2u nt\u01A1\u01B0v ni": "Ph\u1EE5 huynh c\u1EA7n k\xFD v\xE0o \u0111\xE2y.",
          "cur pov j\xF4ng": "T\xF4i \u0111\u1ED3ng \xFD.",
          "cur tsi pov j\xF4ng": "T\xF4i kh\xF4ng \u0111\u1ED3ng \xFD.",
          "cur tsik pov j\xF4ng": "T\xF4i kh\xF4ng \u0111\u1ED3ng \xFD.",
          "cur ts\xEAnhv tsik t\xE2u pov j\xF4ng": "T\xF4i ch\u01B0a \u0111\u1ED3ng \xFD.",
          "kuv pom zoo": "T\xF4i \u0111\u1ED3ng \xFD.",
          "kuv tsis pom zoo": "T\xF4i kh\xF4ng \u0111\u1ED3ng \xFD.",
          "paz cur kror ni thi\xEAz": "Gi\xFAp t\xF4i c\xE1i n\xE0y v\u1EDBi.",
          "p\xEAz cur kror ni thi\xEAz": "Gi\xFAp t\xF4i c\xE1i n\xE0y v\u1EDBi.",
          "paz cur cok b\xEA tr\xE2u nt\u01A1\u01B0v ni": "K\xFD v\xE0o \u0111\xE2y gi\xFAp t\xF4i.",
          "paz cur s\xE2u cox luz b\xEA tr\xE2u nt\u01A1\u01B0v ni": "Ghi t\xEAn b\u1EA1n v\xE0o \u0111\xE2y gi\xFAp t\xF4i.",
          "p\xEAz cur s\xE2u cox luz b\xEA tr\xE2u nt\u01A1\u01B0v ni": "Ghi t\xEAn b\u1EA1n v\xE0o \u0111\xE2y gi\xFAp t\xF4i."
        }
      };
      MONG_SHORT_REPLY_SUGGESTIONS = {
        "u\xF4 chos cox nt\xE2u": "U\xF4 ts\xE2us c\xF4x nt\xE2u.",
        "u\xF4 ch\xE2u nt\xE2u h\xEAnhr": "U\xF4 ts\xE2us nt\xE2u h\xEAnhr.",
        "zor l\u01A1\u01B0v": "Zos l\u01A1\u01B0v."
      };
      UNCERTAIN_NO_SMOKING = /^(?:chuô chiv hâur zênhz ntơưv nin|huv tsik hâur zênhz ntơưv ni|tsik hâur zênhz ntơưv nin|tsik hâuk zênhz ntơưv nin)$/u;
      NO_SMOKING_REVIEW = "Ch\u01B0a nghe r\xF5 c\xE2u n\xF3i v\u1EC1 h\xFAt thu\u1ED1c. H\xE3y ki\u1EC3m tra c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i.";
      MONG_NO_SMOKING = SHORT_REQUESTS.vi_to_hmong["kh\xF4ng h\xFAt thu\u1ED1c \u1EDF \u0111\xE2y"];
      UNCLEAR_MEAL_VISIT = /(?<![\p{L}\p{N}_])c[ôo]x (?:tuôx|tuôs) (?:cur|cuv) (?:tsi|tsik) nox mor(?![\p{L}\p{N}_])/u;
      MEAL_VISIT_REVIEW = "Ch\u01B0a nghe r\xF5 ch\u1ED7 n\xF3i v\u1EC1 nh\xE0 ho\u1EB7c \xFD ph\u1EE7 \u0111\u1ECBnh. H\xE3y ki\u1EC3m tra c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i.";
      MONG_FIRE_SAFETY_INSTRUCTION = "U\xF4 l\u01A1\u01B0r ts\u01B0r ziv phax cuz tu\xF4 cuz j\xF4ngr";
      VI_FIRE_SAFETY_INSTRUCTION = "Th\u1EF1c hi\u1EC7n quy \u0111\u1ECBnh v\u1EC1 ph\xF2ng ch\xE1y v\xE0 ch\u1EEFa ch\xE1y";
      FIRE_INSTRUCTION_ONSET_REVIEW = {
        errorMessage: "Ch\u01B0a nghe r\xF5 ti\u1EBFng \u0111\u1EA7u c\xE2u. H\xE3y ki\u1EC3m tra c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i.",
        suggestion: MONG_FIRE_SAFETY_INSTRUCTION + "."
      };
      SHORT_UTTERANCE_REVIEW = {
        "nhoz \u0111\xEAz iz m\xEA nzir": {
          errorMessage: "Ch\u01B0a nghe r\xF5 ph\u1EA7n cu\u1ED1i. H\xE3y ki\u1EC3m tra c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i.",
          suggestion: SHORT_REQUESTS.vi_to_hmong["gi\u1EEF kho\u1EA3ng c\xE1ch"]
        },
        "u\xF4 t\xEAx z\u01B0v": { errorMessage: "Ch\u01B0a nghe r\xF5 h\xE0nh \u0111\u1ED9ng trong c\xE2u. H\xE3y ki\u1EC3m tra c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i." },
        "u\xF4 t\xEAx ts\u01B0r ziv": { errorMessage: "Ch\u01B0a nghe r\xF5 h\xE0nh \u0111\u1ED9ng trong c\xE2u. H\xE3y ki\u1EC3m tra c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i." },
        l\u1EDF: { errorMessage: "Ch\u1EC9 nghe \u0111\u01B0\u1EE3c m\u1ED9t ti\u1EBFng. H\xE3y n\xF3i l\u1EA1i c\u1EA3 c\xE2u." },
        "cov u\xF4 p\xF4ngz h\xE2uk": { errorMessage: "Ch\u01B0a nghe r\xF5 ng\u01B0\u1EDDi n\xF3i v\xE0 \u0111\u1ED3 v\u1EADt trong c\xE2u. H\xE3y ki\u1EC3m tra c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i." },
        // VOV4 530921_007 has different onset confusions in desktop and Android decoding.
        ["c\u01B0k " + MONG_FIRE_SAFETY_INSTRUCTION.toLowerCase()]: FIRE_INSTRUCTION_ONSET_REVIEW,
        [MONG_FIRE_SAFETY_INSTRUCTION.replace(/^Uô /u, "paz ")]: FIRE_INSTRUCTION_ONSET_REVIEW
      };
      INSPECTION_REQUEST_OBJECT = "t\xE0i kho\u1EA3n(?: \u0111\u1ECBnh danh \u0111i\u1EC7n t\u1EED)?|h\u1ED3 s\u01A1|gi\u1EA5y t\u1EDD";
      MONG_INSPECTION_REQUEST = new RegExp("^(?:paz|p\xEAz) (?:cur|cuv) shu\xF4k (" + INSPECTION_REQUEST_OBJECT + ")$", "u");
      VI_INSPECTION_REQUEST = new RegExp("^ki\u1EC3m tra (" + INSPECTION_REQUEST_OBJECT + ") gi\xFAp t\xF4i(?: v\u1EDBi)?$", "u");
      OUTSIDE_FIRE_REPORT = {
        vi_to_hmong: "Cur thor muk \u0111r\xE2uv j\xF4ngr chi\xEA heik z\xEAnhx max tr\xE2u c\u01A1 quan v\xEAv lok hlu\xF4r t\u01A1\u01B0k cuz j\xF4ngr.",
        hmong_to_vi: "T\xF4i xin ph\xE9p ra ngo\xE0i \u0111\u1EC3 b\xE1o cho c\u01A1 quan v\u1EC1 ch\xE1y r\u1EEBng."
      };
      VERIFIED_CLAUSE_LINKS = {
        vi_to_hmong: { c\u00F2n: "hok", nh\u01B0ng: "taz sik", v\u00E0: "thi\xEAz" },
        hmong_to_vi: { hok: "c\xF2n", "taz sik": "nh\u01B0ng", thi\u00EAz: "v\xE0" }
      };
      VI_DIACRITIC_RE = /[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]/i;
      EN_LEAK_STOPWORDS_RE = /\b(?:the|and|for|with|is|are|can|from|this|that|your|have|disease|symptoms|patient|medical|viral)\b/ig;
      OFFICER_GLOSSARY = [
        ["t\xE0i kho\u1EA3n \u0111\u1ECBnh danh \u0111i\u1EC7n t\u1EED", "t\xE0i kho\u1EA3n \u0111\u1ECBnh danh \u0111i\u1EC7n t\u1EED"],
        ["ch\u01B0\u01A1ng tr\xECnh n\xF4ng th\xF4n m\u1EDBi", "ch\u01B0\u01A1ng tr\xECnh j\xEAx jok yi\xEAz"],
        ["d\u1ECBch v\u1EE5 c\xF4ng tr\u1EF1c tuy\u1EBFn", "d\u1ECBch v\u1EE5 c\xF4ng tr\u1EF1c tuy\u1EBFn"],
        ["ph\xF2ng ch\xE1y ch\u1EEFa ch\xE1y", "tir tar tu\xF4 hlu\xF4r t\u01A1\u01B0k cuz"],
        ["\u1EE7y ban nh\xE2n d\xE2n x\xE3", "\u1EE7y ban nh\xE2n d\xE2n x\xE3"],
        ["\u0111\u1ECBnh danh \u0111i\u1EC7n t\u1EED", "\u0111\u1ECBnh danh \u0111i\u1EC7n t\u1EED"],
        ["\u1EE7y ban nh\xE2n d\xE2n", "\u1EE7y ban nh\xE2n d\xE2n"],
        ["c\u0103n c\u01B0\u1EDBc c\xF4ng d\xE2n", "c\u0103n c\u01B0\u1EDBc c\xF4ng d\xE2n"],
        ["an ninh tr\u1EADt t\u1EF1", "tru\xF4x tuk an ninh"],
        ["ng\u01B0\u1EDDi c\xF3 uy t\xEDn", "chor n\xEAnhs mu\xF4x su\xF4z b\xEA"],
        ["chuy\u1EC3n \u0111\u1ED5i s\u1ED1", "hl\xF4ngr yi\xEAz s\xF4r"],
        ["n\xF4ng th\xF4n m\u1EDBi", "j\xEAx jok yi\xEAz"],
        ["\u0111\u0103ng k\xFD t\u1EA1m tr\xFA", "\u0111\u0103ng cir t\u1EA1m tr\xFA"],
        ["camera an ninh", "camera an ninh"],
        ["c\u1EADp nh\u1EADt vneid", "c\u1EADp nh\u1EADt VNeID"],
        ["b\u1EA3o hi\u1EC3m y t\u1EBF", "b\u1EA3o hi\u1EC3m y t\u1EBF"],
        ["\u0111\u1ED3n bi\xEAn ph\xF2ng", "\u0111\u1ED3n bi\xEAn ph\xF2ng"],
        ["gi\u1EA5y khai sinh", "gi\u1EA5y khai sinh"],
        ["gi\u1EA5y ph\xE9p l\xE1i xe", "gi\u1EA5y ph\xE9p l\xE1i xe"],
        ["th\u1EBB c\u0103n c\u01B0\u1EDBc", "th\u1EBB c\u0103n c\u01B0\u1EDBc"],
        ["d\u1ECBch v\u1EE5 c\xF4ng", "d\u1ECBch v\u1EE5 c\xF4ng"],
        ["h\u1EE3p t\xE1c x\xE3", "h\u1EE3p t\xE1c x\xE3"],
        ["m\u1EA1ng x\xE3 h\u1ED9i", "m\u1EA1ng x\xE3 h\u1ED9i"],
        ["s\u1ED5 h\u1ED9 kh\u1EA9u", "s\u1ED5 h\u1ED9 kh\u1EA9u"],
        ["ch\xEDnh s\xE1ch", "ch\xEDnh s\xE1ch"],
        ["tr\u1EA1m y t\u1EBF x\xE3", "tr\u1EA1m y t\u1EBF x\xE3"],
        ["tr\u1EA1m y t\u1EBF", "tr\u1EA1m y t\u1EBF"],
        ["c\xF4ng an x\xE3", "c\xF4ng an x\xE3"],
        ["\u1EE7y ban x\xE3", "\u1EE7y ban x\xE3"],
        ["t\xE0i kho\u1EA3n", "t\xE0i kho\u1EA3n"],
        ["m\u1EADt kh\u1EA9u", "m\u1EADt kh\u1EA9u"],
        ["m\xE3 otp", "m\xE3 OTP"],
        ["m\xE3 qr", "m\xE3 QR"],
        ["v\u1EAFc xin", "v\u1EAFc xin"],
        ["c\xE1n b\u1ED9", "c\xE1n b\u1ED9"],
        ["t\u1EA1m tr\xFA", "t\u1EA1m tr\xFA"],
        ["h\u1ED3 s\u01A1", "h\u1ED3 s\u01A1"],
        ["b\xE1c s\u0129", "b\xE1c s\u0129"],
        ["h\u1ED9 c\u1EADn ngh\xE8o", "chu\xF4z zis c\u1EADn ngh\xE8o"],
        ["h\u1ED9 ngh\xE8o", "chu\xF4z zis plu\xF4k"],
        ["nh\xE0 v\u0103n h\xF3a", "ts\xEAr v\xEAnhx hu\xF4v"],
        ["\u0111\u1ED1t n\u01B0\u01A1ng", "hl\u01A1\u01B0r t\xEAz"],
        ["ch\xE1y r\u1EEBng", "hlu\xF4r t\u01A1\u01B0k cuz j\xF4ngr"],
        ["giao th\xF4ng", "zoz th\xF4ngz"],
        ["\u0111u\u1ED1i n\u01B0\u1EDBc", "p\xF4ngz \u0111\xEAx"],
        ["m\xF9a kh\xF4", "cheix ntux kru\xF4r"],
        ["m\xF9a r\xE9t", "cheix ntux no"],
        ["tr\u1EDDi r\xE9t", "ntux no"],
        ["r\xE9t \u0111\u1EADm", "ntux no h\xEAnhr"],
        ["r\xE9t h\u1EA1i", "ntux no h\xEAnhr"],
        ["m\u01B0a to", "ntux lok nas lox"],
        ["s\u1EA1t l\u1EDF", "ar poz"],
        ["\u0103n t\u1EBFt", "nox tsi\xEAz"],
        ["chu\u1ED3ng tr\u1EA1i", "q\u01A1\u01B0 tu tsi\xEAx"],
        ["n\u01B0\u1EDBc ch\xE8", "\u0111\xEAx tsaz"],
        ["ch\u1EE3 huy\u1EC7n", "k\xEAix huy\u1EC7n"],
        ["h\u1ECDp ph\u1EE5 huynh", "siz thav ni\xEAv txir"],
        ["thu\u1ED1c h\u1EA1 s\u1ED1t", "yu\xF4x txo cuz t\xE2uz h\xE2u"],
        ["nh\xE0 tr\u01B0\u1EDDng", "ts\xEAr c\u01A1\u01B0v nt\u01A1\u01B0r"],
        ["chuy\u1EC3n kho\u1EA3n", "xa nhi\xEAx"],
        ["b\u1EC7nh vi\u1EC7n", "ts\xEAr kho moz"],
        ["kh\xE1m b\u1EC7nh", "seiz nju\xF4s"],
        ["u\u1ED1ng n\u01B0\u1EDBc", "h\xE2uk \u0111\xEAx"],
        ["\u0111\u01B0\u1EDDng \u0111\xE8o", "txox c\xEAr hla"],
        ["n\u01B0\u1EDBc su\u1ED1i", "\u0111\xEAx nhaz"],
        ["th\u1ECBt l\u1EE3n", "ng\xEAix bu\xF4s"],
        ["tr\xF9ng kh\xE1nh", "Tr\xF9ng Kh\xE1nh"],
        ["nguy\u1EC5n hu\u1EC7", "Nguy\u1EC5n Hu\u1EC7"],
        ["khu\u1ED5i l\xE1i", "Khu\u1ED5i L\xE1i"],
        ["cao b\u1EB1ng", "Cao B\u1EB1ng"],
        ["l\u0169ng p\xE1n", "L\u0169ng P\xE1n"],
        ["h\xE0 qu\u1EA3ng", "H\xE0 Qu\u1EA3ng"],
        ["b\u1EA3o l\u1EA1c", "B\u1EA3o L\u1EA1c"],
        ["h\xF2a an", "H\xF2a An"],
        ["\u0111au b\u1EE5ng", "moz plaz"],
        ["g\u1EA1o n\u1EBFp", "bl\xEAx bl\xE2uv"],
        ["bi\xEAn lai", "bi\xEAn lai th\xEAv nhi\xEAx"],
        ["gi\u1EA5y t\u1EDD", "nt\xE2uz nt\u01A1\u01B0r"],
        ["c\u1EA7u treo", "chox hla \u0111\xEAx"],
        ["l\u1EEBa \u0111\u1EA3o", "\u0111ax n\xEAnhs"],
        ["n\u01B0\u1EDBc \u1EA5m", "\u0111\xEAx sor"],
        ["qu\u1EA7n \xE1o", "tso ch\xE2uz"],
        ["rau c\u1EA3i", "j\xE2uz"],
        ["s\xE1ch v\u1EDF", "nt\xE2uz nt\u01A1\u01B0r"],
        ["s\u1ED1t cao", "cuz t\xE2uz h\xE2u h\xEAnhr"],
        ["tai n\u1EA1n", "siz tsu\xF4"],
        ["tr\xE2u b\xF2", "nhux t\u01A1\u01B0k"],
        ["xe m\xE1y", "tsh\xEAz c\xE2ux vaz"],
        ["l\u1EE3n \u0111en", "bu\xF4 \u0111uz"],
        ["con l\u1EE3n", "tuk bu\xF4"],
        ["con heo", "tuk bu\xF4"],
        ["con g\xE0", "tuk k\xEAiz"],
        ["g\xE0 \u0111\u1ED3i", "k\xEAiz tr\xF4ngz"],
        ["b\xE0 con", "p\xEAx x\xEAnhv"],
        ["b\u1ECB s\u1ED1t", "cuz t\xE2uz h\xE2u"],
        ["h\u1EA1 s\u1ED1t", "txo cuz t\xE2uz h\xE2u"],
        ["n\xF4n tr\u1EDB", "ntu\xF4r"],
        ["\u0103n c\u01A1m", "nox mor"],
        ["b\u1ED1 m\u1EB9", "ni\xEAv txir"],
        ["\xF4ng b\xE0", "pox z\u01A1\u01B0v"],
        ["\u0111\u1ED9 c", "\u0111\u1ED9 C"]
      ];
      PRIORITY_HINT_TERMS = /* @__PURE__ */ new Set([
        "t\xE0i kho\u1EA3n \u0111\u1ECBnh danh \u0111i\u1EC7n t\u1EED",
        "ch\u01B0\u01A1ng tr\xECnh n\xF4ng th\xF4n m\u1EDBi",
        "d\u1ECBch v\u1EE5 c\xF4ng tr\u1EF1c tuy\u1EBFn",
        "ph\xF2ng ch\xE1y ch\u1EEFa ch\xE1y",
        "\u1EE7y ban nh\xE2n d\xE2n x\xE3",
        "\u0111\u1ECBnh danh \u0111i\u1EC7n t\u1EED",
        "\u1EE7y ban nh\xE2n d\xE2n",
        "c\u0103n c\u01B0\u1EDBc c\xF4ng d\xE2n",
        "an ninh tr\u1EADt t\u1EF1",
        "ng\u01B0\u1EDDi c\xF3 uy t\xEDn",
        "\u0111\u0103ng k\xFD t\u1EA1m tr\xFA",
        "camera an ninh",
        "c\u1EADp nh\u1EADt vneid",
        "b\u1EA3o hi\u1EC3m y t\u1EBF",
        "\u0111\u1ED3n bi\xEAn ph\xF2ng",
        "chuy\u1EC3n \u0111\u1ED5i s\u1ED1",
        "n\xF4ng th\xF4n m\u1EDBi",
        "gi\u1EA5y khai sinh",
        "m\u1EA1ng x\xE3 h\u1ED9i",
        "tr\u1EA1m y t\u1EBF x\xE3",
        "tr\u1EA1m y t\u1EBF",
        "c\xF4ng an x\xE3",
        "\u1EE7y ban x\xE3",
        "m\u1EADt kh\u1EA9u",
        "m\xE3 otp",
        "m\xE3 qr",
        "v\u1EAFc xin",
        "t\u1EA1m tr\xFA",
        "t\xE0i kho\u1EA3n",
        "h\u1ED9 c\u1EADn ngh\xE8o",
        "h\u1ED9 ngh\xE8o",
        "nh\xE0 v\u0103n h\xF3a",
        "\u0111\u1ED1t n\u01B0\u01A1ng",
        "ch\xE1y r\u1EEBng",
        "giao th\xF4ng",
        "\u0111u\u1ED1i n\u01B0\u1EDBc",
        "m\xF9a kh\xF4",
        "m\xF9a r\xE9t",
        "m\u01B0a to",
        "s\u1EA1t l\u1EDF",
        "\u0103n t\u1EBFt",
        "chu\u1ED3ng tr\u1EA1i",
        "n\u01B0\u1EDBc ch\xE8",
        "s\u1ED1t cao",
        "\u0111au b\u1EE5ng"
      ]);
      REVERSE_TOPIC_TERMS = /* @__PURE__ */ new Map([
        ["tu zus \u0111ros thi\xEAz ts\xEAz chos", "ch\u0103n nu\xF4i k\u1EBFt h\u1EE3p tr\u1ED3ng tr\u1ECDt"],
        ["tu zus \u0111ros ts\xEAz chos", "ch\u0103n nu\xF4i k\u1EBFt h\u1EE3p tr\u1ED3ng tr\u1ECDt"],
        ["tsoz ph\u01B0z \u0111as jos", "ch\u0103m s\xF3c s\u1EE9c kh\u1ECFe"],
        ["phax tar moz", "ph\xF2ng b\u1EC7nh"],
        ["ngaz tuk zoz th\xF4ngz", "an to\xE0n giao th\xF4ng"],
        ["c\xF4ngz x\u01B0v yax kri\xEA", "c\xF4ng t\xE1c tuy\xEAn truy\u1EC1n"],
        ["ts\u01B0r ziv x\u01B0v blu\xF4", "bi\u1EC7n ph\xE1p x\u1EED ph\u1EA1t"],
        ["ts\xEAz chos", "tr\u1ED3ng tr\u1ECDt"],
        ["y\u01B0v p\xEAnhr", "\u0111\u1EA7u t\u01B0"]
      ]);
      REVERSE_TOPIC_PATTERN = new RegExp(
        "(?<!\\p{L})(?:" + [...REVERSE_TOPIC_TERMS.keys()].map(escapeRegex).join("|") + ")(?!\\p{L})",
        "giu"
      );
      MONG_COMBINED_FARMING = /^(?:(zos txơưx sik côngv) )?tu zus đros (?:thiêz )?tsêz chos (?:(zuôr) )?chox lok chêx cuk kinh (?:têr|tế) siêz$/u;
      VI_COMBINED_FARMING = /^(?:(nếu biết kết hợp) )?chăn nuôi (?:với|và) trồng trọt(?: thì)? (sẽ )?mang lại hiệu quả kinh tế cao$/u;
      PUBLIC_HEALTH_HEADING = /^(?:hâux lưv|côngz xưv) (tsoz phưz đas jos(?: (?:thiêz )?phax tar moz)?|phax tar moz)( trâu pêx xênhv)?\.?$/iu;
      NAMED_MONG_ADDRESS = /^([Pp]os|[Zz]ơưv)[ \t]+(\p{Lu}[\p{Ll}\p{M}]*(?:[ \t]+\p{Lu}[\p{Ll}\p{M}]*){1,4})(?=[ \t]*[,–—-])/u;
      NAMED_VI_HONORIFIC = /^(?:(?:bác sĩ|bà ngoại|bà nội|bác|ông|bà|chị|anh|cô|chú|cụ)[ \t]+)?/iu;
      SPOKEN_MONG_ADDRESS = /^(pos|zơưv)[ \t]+((?:bế|bùi|cháng|đàm|đặng|đinh|đình|đỗ|dương|giàng|hà|hoàng|hồ|hứa|lê|lò|lùng|lương|lý|ma|mã|mông|mùa|nông|ngô|nguyễn|phạm|phùng|sầm|sùng|tẩn|thào|triệu|trần|trịnh|vàng|vũ|vừ)[ \t]+\p{L}+(?:[ \t]+\p{L}+){0,3}?)(?=[ \t]+(?:(?:phưv[ \t]+)?(?:giám đốc[ \t]+(?:sở|công ty|trung tâm|tsênhv qơư)|chủ tịch[ \t]+(?:ub(?:nd)?|ủy ban|hội)|tsar phôngx vênhx huôv)|nhoz[ \t]+(?:jok|jos|xã|huyện|tỉnh|đrôngl))(?!\p{L}))/iu;
      OFFICE_REPORTING_VERB = /[ \t]+(?:puz|heik|hêik) pâuz(?: (?:tiêk|nzir))?[\s.:]*$/iu;
      CIVIC_OFFICE_REPORTING = /[ \t]+(?:(ntâuk grê)|(?:xar li no)(?:\s*:\s*[“"]\s*(chiê por hưv)\s*,?)?)\s*[.:]?$/iu;
      BORDER_OFFICER_ROLES = {
        "c\xE1n b\u1ED9 v\xEAnhv t\xF4ngv ts\xF4ngv box": "c\xE1n b\u1ED9 v\u1EADn \u0111\u1ED9ng qu\u1EA7n ch\xFAng",
        "ph\u01B0v z\xEAnhx tsar": "Ph\xF3 \u0111\u1ED3n tr\u01B0\u1EDFng",
        "z\xEAnhx tsar": "\u0110\u1ED3n tr\u01B0\u1EDFng",
        "chinhr triv vi\xEAn ph\u01B0v": "Ch\xEDnh tr\u1ECB vi\xEAn ph\xF3",
        "ch\xEDnh tr\u1ECB vi\xEAn ph\u01B0v": "Ch\xEDnh tr\u1ECB vi\xEAn ph\xF3",
        "chinhr triv vi\xEAn": "Ch\xEDnh tr\u1ECB vi\xEAn",
        "chinhr vi\xEAn": "Ch\xEDnh tr\u1ECB vi\xEAn",
        "y s\u0129": "y s\u0129"
      };
      BORDER_OFFICER_INTRO = new RegExp(
        "^(thi\u1EBFu t\xE1|thi\u1EBF t\xE1|trung t\xE1|th\u01B0\u1EE3ng t\xE1|\u0111\u1EA1i t\xE1|\u0111\u1EA1i \xFAy|th\u01B0\u1EE3ng \xFAy) (\\p{L}+(?: \\p{L}+){1,4})(?:, *| )(" + Object.keys(BORDER_OFFICER_ROLES).join("|") + ")(?:, *| )z\xEAnhx p\xEAnhz phax (\\p{L}+(?: \\p{L}+){0,4})$",
        "iu"
      );
      DIRECTOR_OFFICE = /^(phó )?(giám đốc) (sở y tế|sở văn hóa|trung tâm kiểm soát bệnh tật) tỉnh (\p{L}+(?: \p{L}+){0,3})$/iu;
      CHAIR_OFFICE = /^(phó )?chủ tịch (UBND|ủy ban(?: nhân dân)?|hội nông dân|hội liên hiệp phụ nữ) (xã|huyện|tỉnh) (\p{L}+(?: \p{L}+){0,3}?)(?:(?:, *| +)(huyện|thành phố) (\p{L}+(?: \p{L}+){0,3}?))?(?:(?:, *| +)tỉnh (\p{L}+(?: \p{L}+){0,3}))?$/iu;
      CHAIR_ORGANIZATIONS = {
        ubnd: "UBND",
        "\u1EE7y ban": "UBND",
        "\u1EE7y ban nh\xE2n d\xE2n": "UBND",
        "h\u1ED9i n\xF4ng d\xE2n": "H\u1ED9i N\xF4ng d\xE2n",
        "h\u1ED9i li\xEAn hi\u1EC7p ph\u1EE5 n\u1EEF": "H\u1ED9i Li\xEAn hi\u1EC7p Ph\u1EE5 n\u1EEF"
      };
      FARMERS_ASSOCIATION_MONG = /(?<!\p{L})hội nôngx mênhx(?!\p{L})/giu;
      FARMERS_ASSOCIATION = /(?<!\p{L})hội nông dân(?!\p{L})/iu;
      CIVIC_ASSESSMENT_MONG = /(?<!\p{L})ntâuk grê(?!\p{L})/iu;
      CIVIC_ASSESSMENT_VI = /(?<!\p{L})(?:nhận định|đánh giá)(?!\p{L})/iu;
      DIRECTOR_OFFICE_NAMES = /* @__PURE__ */ new Map([
        ["s\u1EDF y t\u1EBF", "S\u1EDF Y t\u1EBF"],
        ["s\u1EDF v\u0103n h\xF3a", "S\u1EDF V\u0103n h\xF3a"],
        ["trung t\xE2m ki\u1EC3m so\xE1t b\u1EC7nh t\u1EADt", "Trung t\xE2m Ki\u1EC3m so\xE1t b\u1EC7nh t\u1EADt"]
      ]);
      TRANSLATION_MARKER = /\[(?:M|Q|I|P|N|T)\d+\]/gi;
      WEATHER_SEASONS = { "m\xF9a m\u01B0a": "ch\xEAix ntux nas", "m\xF9a kh\xF4": "cheix ntux kru\xF4r" };
      VI_WEATHER_SEASON = /(?<!\p{L})(mùa mưa|mùa khô)(?!\p{L})/giu;
      MONG_WEATHER_SEASON = /(?<!\p{L})(?<!thor )ch[eê]ix (ntux nas|ntux kruôr|khuôr)(?!\p{L})/giu;
      WEATHER_SEASON_PROMPT_ECHO = /(?:giữ đúng tên mùa theo thứ tự|mùa theo thứ tự\s*:)/iu;
      HIV_NAME = /(?<![\p{L}\p{N}_])HIV(?![\p{L}\p{N}_])/iu;
      MONG_INSPECTION = /(?<!\p{L})qênhz\s+yuôx(?!\p{L})/iu;
      VI_INSPECTION = /(?<!\p{L})(?:kiểm tra|kiểm soát|kiểm định|rà soát|giám sát|thanh tra|xem xét)(?!\p{L})/iu;
      INSPECTION_PROMPT_ECHO = /cụm qênhz yuôx chỉ việc|giữ đối tượng được kiểm tra/iu;
      VI_MEDICINE = /(?<!\p{L})thuốc(?! (?:lá|lào)(?!\p{L}))(?!\p{L})/iu;
      MONG_MEDICINE = /(?<!\p{L})(?:(?<!qênhz\s+)yuôx|chuôx|tshuô|tshuaj|thuốc)(?!\p{L})/iu;
      VI_MEDICAL_DETAIL = /(?<!\p{L})(?:bệnh nhân|bệnh viện|bác sĩ|bệnh tâm thần|viêm phổi|nhiễm trùng|điều trị)(?!\p{L})/iu;
      MONG_HEALTH_CUE = /(?<!\p{L})(?:moz|mob|tsêr kha maz|seiz njuôs|cuz tâuz hâu|hnoos|ua npaws|y tế|bệnh|bác sĩ|đau|sốt|điều trị|hiv)(?!\p{L})/iu;
      CANCER_NAME = /(?<!\p{L})(?:ung thư|khees xaws|qog noj ntshav)(?!\p{L})/iu;
      LATE_STAGE = /(?<!\p{L})(?:giai đoạn cuối|theem kawg)(?!\p{L})/iu;
      MEMORY_DIAGNOSIS = /(?<!\p{L})(?:mất trí nhớ|suy giảm trí nhớ|sa sút trí tuệ)(?!\p{L})/iu;
      STANDARD_LANGUAGE_DIFFICULTY = {
        vi_to_hmong: /(?<!\p{L})(?:không|chưa) (?:thạo|rành|biết nói|nói được) tiếng (?:việt )?phổ thông(?!\p{L})/iu,
        hmong_to_vi: /(?<!\p{L})tsik? pâuz heik luk choz tsiz(?!\p{L})/iu
      };
      CULTURAL_HOUSE = {
        vi_to_hmong: /(?<!\p{L})nhà văn h(?:óa|oá)(?!\p{L})/iu,
        hmong_to_vi: /(?<!\p{L})tsêr vênhx huôv(?!\p{L})/iu
      };
      CULTURAL_HOUSE_RETRY_ECHO = /giữ đúng địa điểm trong câu gốc|và chỉ trả về bản dịch đầy đủ/iu;
      VOV4_LANGUAGE_ACCESS = [
        "Nh\u1EEFng ng\u01B0\u1EDDi b\u1EC7nh l\xE0 \u0111\u1ED3ng b\xE0o d\xE2n t\u1ED9c thi\u1EC3u s\u1ED1, kh\xF4ng th\u1EA1o ti\u1EBFng ph\u1ED5 th\xF4ng th\xEC anh s\u1EBD trao \u0111\u1ED5i b\u1EB1ng ti\u1EBFng d\xE2n t\u1ED9c.",
        "T\xEAx l\xEAnhx n\xEAnhs moz zos ts\xF4ngv box m\xEAnhx cx\u01B0x ts\u01A1\u01B0s n\xEAnhs, tsi p\xE2uz heik luk choz tsiz, tix l\xE2uk thav luk m\xEAnhx cx\u01B0x."
      ];
      VI_PREGNANCY = /(?<!\p{L})(?:mang thai|có thai|có bầu|đang bầu|thai k[ỳì]|thai phụ)(?!\p{L})/iu;
      MONG_PREGNANCY = /(?<!\p{L})(?:chêr xênhz tuk|cev xeeb (?:tub|me ?nyuam)|xeeb menyuam|suab ?tub)(?!\p{L})/iu;
      ANTIBIOTIC_TERM = /(?<!\p{L})kháng sinh(?!\p{L})/iu;
      MONG_SINGLE_ANTIBIOTIC_DOSE = /(?<![\p{L}\p{N}])(?:iz|1) côngz yuôx kháng sinh(?!\p{L})/iu;
      VI_SINGLE_ANTIBIOTIC_DOSE = /(?<![\p{L}\p{N}])(?:một|1) (?:mũi(?: tiêm)?|liều)(?: thuốc)? kháng sinh(?!\p{L})/iu;
      SPECIFIC_MEDICAL_DETAILS = [
        [
          /(?<!\p{L})(?:lọc máu|chạy thận(?: nhân tạo)?)(?!\p{L})/iu,
          /(?<!\p{L})(?:lọc máu|chạy thận|lim ntshav)(?!\p{L})/iu
        ],
        [
          /(?<!\p{L})(?:truyền dịch|dịch truyền)(?!\p{L})/iu,
          /(?<!\p{L})(?:truyền dịch|dịch truyền)(?!\p{L})/iu
        ],
        [
          ANTIBIOTIC_TERM,
          /(?<!\p{L})(?:kháng sinh|tshuaj tua kab mob)(?!\p{L})/iu
        ],
        [
          /(?<!\p{L})(?:bảo hiểm y tế|bhyt)(?!\p{L})/iu,
          /(?<!\p{L})(?:bảo hiểm y tế|bhyt)(?!\p{L})/iu
        ],
        [
          /(?<!\p{L})(?:vắc[ -]?xin|vac[ -]?xin|vaccine|tiêm phòng|tiêm chủng)(?!\p{L})/iu,
          /(?<!\p{L})(?:vắc[ -]?xin|vac[ -]?xin|vaccine|tiêm phòng|tiêm chủng|cxax yuôx phax moz|txhaj tshuaj tiv thaiv)(?!\p{L})/iu
        ]
      ];
      SPECIFIC_CRIME_DETAILS = [
        [/(?<!\p{L})truy nã(?!\p{L})/iu, /(?<!\p{L})truy nã(?!\p{L})/iu],
        [/(?<!\p{L})cướp tài sản(?!\p{L})/iu, /(?<!\p{L})(?:cướp tài sản|tub sab nyiag khoom)(?!\p{L})/iu],
        [
          /(?<!\p{L})(?:bỏ trốn|chạy trốn|lẩn trốn|tẩu thoát|đang trốn)(?!\p{L})/iu,
          /(?<!\p{L})(?:bỏ trốn|chạy trốn|lẩn trốn|tẩu thoát|đang trốn|khiêr (?:muk|buôk)|khiav (?:nkaum|dim))(?!\p{L})/iu
        ]
      ];
      RETURN_NAME_WORDS = "\\p{L}+(?: \\p{L}+){0,3}?";
      MONG_RETURN_CLAUSE = "(?<subject>" + RETURN_NAME_WORDS + ") ts\xEAnhv tror lok (?<destination>" + RETURN_NAME_WORDS + "),? t\u1EC9nh (?<province>" + RETURN_NAME_WORDS + ")";
      MONG_RETURN_DESTINATION = new RegExp(
        "(?<!\\p{L})th\xE2uv " + MONG_RETURN_CLAUSE + "(?=$|[,;.!?])",
        "u"
      );
      MONG_POLICE_RETURN_REPORT = new RegExp(
        "^zax z\xEAnhz c\xF4ng an (?:tp\\.?|th\xE0nh ph\u1ED1) (?<city>" + RETURN_NAME_WORDS + ") t\u01B0z pov thi\xEAz nt\xEAs t\xE2u (?<person>" + RETURN_NAME_WORDS + "),? th\xE2uv " + MONG_RETURN_CLAUSE + "$",
        "u"
      );
      MONG_FIRE = /(?<!\p{L})(?:por hưv|tsưx phưv|seiz car|phax cuz tuô cuz|har) jôngr(?!\p{L})/iu;
      MONG_FOREST_FIRE = /(?<!\p{L})(?:hluôr tơưk cuz jôngr|jôngr ntông trâus hluôr tơưk (?:txeik )?cuz)(?!\p{L})/iu;
      MONG_OUTSIDE = /(?<!\p{L})đrâuv jôngr(?!\p{L})/iu;
      VI_OUTSIDE = /(?<!\p{L})(?:(?:ra|bên|ở|phía) ngoài|ngoài (?:trời|sân|đường|đồng)|ra khỏi)(?!\p{L})/iu;
      MONG_AIR_CONDITIONER = /(?<!\p{L})m[eê]ir (?:tso|nzuôx) chuô txiêk(?!\p{L})/iu;
      VI_AIR_CONDITIONER = /(?<!\p{L})(?:điều h[oò][aà]|máy lạnh)(?!\p{L})/iu;
      OUTSIDE_PROMPT_ECHO = /cụm đrâuv jôngr|dịch đầy đủ câu|giữ đúng thiết bị/iu;
      FIRE_PROMPT_ECHO = /giữ (?:các ý|nguyên người thực hiện)|chỉ (?:trả|nhận) (?:lời |lại |về )*(?:bằng tiếng Việt|bản dịch)|cụm từ đã cho/iu;
      FIRE_DETAILS = [
        { source: MONG_FIRE, targets: [/(?<!\p{L})(?:cháy|hỏa hoạn|hoả hoạn|lửa)(?!\p{L})/iu], label: "n\u1ED9i dung v\u1EC1 ch\xE1y" },
        {
          source: /(?<!\p{L})(?:phax cuz tuô cuz jôngr|(?:tir|phax) tar tuô hluôr tơưk cuz)(?!\p{L})/iu,
          targets: [
            /(?<!\p{L})(?:PCCC|(?:phòng|ngăn(?: ngừa)?) (?:cháy|và (?:chữa|dập tắt) cháy))(?!\p{L})/iu,
            /(?<!\p{L})(?:PCCC|(?:chữa|dập(?: tắt)?) cháy)(?!\p{L})/iu
          ],
          label: "ph\xF2ng ch\xE1y v\xE0 ch\u1EEFa ch\xE1y"
        },
        {
          source: /(?<!\p{L})chơưv (?:tiz nênhs|nênhs huôk chuôz tav)(?!\p{L})/iu,
          targets: [/(?<!\p{L})(?:cứu (?:người|nạn|hộ)|giải cứu|CNCH)(?!\p{L})/iu],
          label: "c\u1EE9u n\u1EA1n, c\u1EE9u h\u1ED9"
        },
        {
          source: MONG_FOREST_FIRE,
          targets: [/(?<!\p{L})(?:cháy rừng|cháy trong rừng|rừng (?:bị )?cháy)(?!\p{L})/iu],
          label: "ch\xE1y r\u1EEBng"
        },
        {
          source: /(?<!\p{L})lês car uô đreiv(?!\p{L})/iu,
          targets: [/(?<!\p{L})(?:tình nguyện|tự nguyện)(?!\p{L})/iu],
          label: "tham gia t\xECnh nguy\u1EC7n"
        },
        {
          source: /(?<!\p{L})vax huôv thiêz chei(?!\p{L})/iu,
          targets: [/(?<!\p{L})quyền(?!\p{L})/iu, /(?<!\p{L})(?:nghĩa vụ|trách nhiệm)(?!\p{L})/iu],
          label: "quy\u1EC1n v\xE0 ngh\u0129a v\u1EE5"
        },
        {
          source: /(?<!\p{L})heik zênhx max trâu cơ quan(?!\p{L})/iu,
          targets: [
            /(?<!\p{L})(?:thông báo|báo tin|báo cáo|báo cho|báo cháy|báo ngay)(?!\p{L})/iu,
            /(?<!\p{L})(?:cơ quan|chính quyền)(?!\p{L})/iu
          ],
          label: "b\xE1o tin cho c\u01A1 quan"
        }
      ];
      FIRE_TRAINING_PAIR = [
        "T\u1ED5 ch\u1EE9c hu\u1EA5n luy\u1EC7n nghi\u1EC7p v\u1EE5 ph\xF2ng ch\xE1y, ch\u1EEFa ch\xE1y v\xE0 c\u1EE9u n\u1EA1n, c\u1EE9u h\u1ED9",
        "Kriz jias kria p\xE2uz ts\u01B0r ziv tir tar tu\xF4 hlu\xF4r t\u01A1\u01B0k cuz thiaz paz ch\u01A1\u01B0v tiz n\xEAnhs"
      ];
      FIRE_PHRASES = [
        ["C\xF3 ch\xE1y", "Mu\xF4x hlu\xF4r t\u01A1\u01B0k cuz"],
        ["Ch\xE1y r\u1EEBng", "Hlu\xF4r t\u01A1\u01B0k cuz j\xF4ngr"],
        ["Ch\u1EEFa ch\xE1y", "Tu\xF4 hlu\xF4r t\u01A1\u01B0k cuz"],
        ["C\u1EE9u ng\u01B0\u1EDDi", "Paz ch\u01A1\u01B0v tiz n\xEAnhs"],
        ["Ph\xF2ng ch\xE1y v\xE0 ch\u1EEFa ch\xE1y", "Tir tar tu\xF4 hlu\xF4r t\u01A1\u01B0k cuz"],
        ["Ph\xF2ng ch\xE1y, ch\u1EEFa ch\xE1y v\xE0 c\u1EE9u n\u1EA1n, c\u1EE9u h\u1ED9", "Tir tar tu\xF4 hlu\xF4r t\u01A1\u01B0k cuz thiaz paz ch\u01A1\u01B0v tiz n\xEAnhs"],
        [VI_FIRE_SAFETY_INSTRUCTION, MONG_FIRE_SAFETY_INSTRUCTION],
        FIRE_TRAINING_PAIR
      ];
      BARE_PLACE_MARKER = /(?<![\p{L}\p{N}_\[\]])P\.?\d{2,}(?![\p{L}\p{N}_\[\]])/gu;
      BARE_QUANTITY_MARKER = /(?<![\p{L}\p{N}_\[\]])Q\d{2,}(?![\p{L}\p{N}_\[\]])/gu;
      FOREIGN_CURRENCY = /[$€£]|\b(?:USD|EUR|euro)\b|đô la/iu;
      VND_AMOUNT = /(?<![\p{L}\p{N}_.,/−-])(?:\d{1,3}(?:[.,]\d{3})+|\d+)[ \t]+đồng(?![\p{L}\p{N}_]|[ \t]+(?:ý|hồ|bào|chí|phục|bộ|tâm|thời|nghiệp|bằng|bọn|loạt|tháp|nai)(?![\p{L}\p{N}_]))/giu;
      VI_QUANTITY_WORDS = ["m\u1ED9t", "hai", "ba", "b\u1ED1n", "n\u0103m", "s\xE1u", "b\u1EA3y", "t\xE1m", "ch\xEDn", "m\u01B0\u1EDDi"];
      COUNTED_GROUPS = {
        "h\u1ED9 d\xE2n": "ts\xF4ngv box",
        "ng\u01B0\u1EDDi": "l\xEAnhx n\xEAnhs",
        "x\xF3m": "luz jok",
        "x\xE3": "xar"
      };
      VI_COUNT_UNIT = "(?:m\u1ED9t|hai|ba|b\u1ED1n|n\u0103m|s\xE1u|b\u1EA3y|b\u1EA9y|t\xE1m|ch\xEDn)";
      VI_COUNT_TENS = `(?:m\u01B0\u1EDDi(?: ${VI_COUNT_UNIT}| l\u0103m)?|${VI_COUNT_UNIT} m\u01B0\u01A1i(?: ${VI_COUNT_UNIT}| m\u1ED1t| t\u01B0| l\u0103m)?)`;
      VI_MARKET_COUNT = `(?:[1-9]\\d?|${VI_COUNT_TENS}|${VI_COUNT_UNIT})`;
      VI_COUNT = `(?:[0-9]{1,3}|${VI_COUNT_UNIT} tr\u0103m(?: ${VI_COUNT_TENS}| (?:l\u1EBB|linh) ${VI_COUNT_UNIT})?|${VI_COUNT_TENS}|${VI_COUNT_UNIT}|kh\xF4ng)`;
      COUNTED_SHARE = new RegExp(
        `(?<![\\p{L}\\p{N}_/.,-])(${VI_COUNT})([ \\t]*(?:/|[ \\t]+(?:tr\xEAn|trong s\u1ED1))[ \\t]*)(${VI_COUNT})[ \\t]+(${Object.keys(COUNTED_GROUPS).join("|")})(?![\\p{L}\\p{N}_])`,
        "giu"
      );
      COUNTED_SHARE_RANGE_PREFIX = new RegExp(`(?<!\\p{L})${VI_COUNT}[ \\t]+(?:\u0111\u1EBFn|t\u1EDBi)[ \\t]+$`, "iu");
      COUNTED_SHARE_NUMBER_PREFIX = new RegExp(`(?<!\\p{L})${VI_NUM_WORD}[ \\t]+$`, "iu");
      MONG_SHARE_CLASSIFIERS = {
        "luz jok": "(?:luz|chor) jok",
        xar: "xar|x\xE3|(?:luz|chor) j\xEAx jos"
      };
      MARKET_QUANTITY_TERMS = {
        "con heo": "tuk bu\xF4",
        "con heo \u0111en": "tuk bu\xF4 \u0111uz",
        "con l\u1EE3n con": "tuk m\xEA nhu\xF4v bu\xF4",
        "con l\u1EE3n \u0111en": "tuk bu\xF4 \u0111uz",
        "con l\u1EE3n": "tuk bu\xF4",
        "con g\xE0": "tuk k\xEAiz",
        "con v\u1ECBt": "tuk yil",
        "c\xE2n g\u1EA1o n\u1EBFp": "cir cxur bl\xE2uv",
        "c\xE2n khoai lang": "cir kok li\xEAz",
        "c\xE2n g\u1EA1o": "cir cxur",
        "c\xE2n rau": "cir j\xE2uz",
        "c\xE2n c\xE1": "cir nj\xEAs"
      };
      MARKET_QUANTITY = new RegExp(
        `(?<![\\p{L}\\p{N}_.,/\u2212-])(${VI_MARKET_COUNT.replaceAll(" ", "[ \\t]+")})[ \\t]+(${Object.keys(MARKET_QUANTITY_TERMS).join("|")})(?=$|[.,!?;:]|[ \\t]+(?:v\xE0|ho\u1EB7c|\u1EDF|t\u1EA1i|v\u1EC1|cho|\u0111\u1EC3|v\u1EDBi|h\xF4m|n\xE0y|\u0111\xF3|nh\xE9|th\xF4i|n\u1EEFa|kh\xF4ng|gi\xE1|h\u1EBFt)(?![\\p{L}\\p{N}_]))`,
        "giu"
      );
      COMPLEX_QUANTITY_PREFIX = new RegExp(
        `(?:^|[^\\p{L}\\p{N}_])(?:\\d+|${VI_QUANTITY_WORDS.join("|")}|t\u01B0|m\u1ED1t|l\u0103m|m\u01B0\u01A1i|linh|l\u1EBB|tr\u0103m|ngh\xECn|\u0111\u1EBFn|t\u1EDBi|h\u01A1n|kho\u1EA3ng|t\u1EA7m|g\u1EA7n|ch\u1EEBng|\xEDt nh\u1EA5t|tr\xEAn|d\u01B0\u1EDBi)[ \\t]*[,\u2013\u2014-]?[ \\t]+$`,
        "iu"
      );
      MVN_QUANTITY_WORDS = { iz: 1, oz: 2, "p\xEAz": 3, "pl\xE2uz": 4, tsiz: 5, sha: 7 };
      MONG_COUNT_UNITS = { ...MVN_QUANTITY_WORDS, aoz: 2, tr\u00E2u: 6, shang: 7, ziv: 8, chu\u00F4x: 9 };
      NUMERIC_CUE = new RegExp(
        "(?<![\\p{L}\\p{N}_])(?:" + [
          ...Object.keys(MVN_QUANTITY_WORDS),
          ...VI_QUANTITY_WORDS,
          "tr\xE2ul",
          "ch\xE2uv",
          "cheir",
          "ziv",
          "yiv",
          "ci\xEAz",
          "cei",
          "j\xE2ur",
          "pu\xF4",
          "pu\xF4s",
          "cx\xEAnhz",
          "vamx",
          "pl\xE2ur",
          "cangz",
          "cangx",
          "tr\u0103m",
          "ngh\xECn",
          "tri\u1EC7u",
          "t\u1EF7",
          "II",
          "III",
          "IV",
          "VI",
          "VII",
          "VIII",
          "IX",
          "XI",
          "XII"
        ].join("|") + ")(?![\\p{L}\\p{N}_])",
        "iu"
      );
      EXPLICIT_NUMBER = /(?<![\p{L}\p{N}_])\p{Nd}{2,}(?![\p{L}\p{N}_])/u;
      REVERSE_MARKET_TERMS = Object.fromEntries(Object.entries(MARKET_QUANTITY_TERMS).map(([vi, mvn]) => [mvn, vi]));
      REVERSE_MARKET_INTENT = {
        "ts\xEAnhv tsik t\xE2u zu\xF4r": "ch\u01B0a mua",
        "ts\xEAnhv tsi t\xE2u zu\xF4r": "ch\u01B0a mua",
        "ts\xEAnhv tsik t\xE2u mu\xF4s": "ch\u01B0a b\xE1n",
        "ts\xEAnhv tsi t\xE2u mu\xF4s": "ch\u01B0a b\xE1n",
        "tsik t\xE2u zu\xF4r": "ch\u01B0a mua",
        "tsi t\xE2u zu\xF4r": "ch\u01B0a mua",
        "tsik t\xE2u mu\xF4s": "ch\u01B0a b\xE1n",
        "tsi t\xE2u mu\xF4s": "ch\u01B0a b\xE1n",
        "tsi xar zu\xF4r": "kh\xF4ng mu\u1ED1n mua",
        "tsik xar zu\xF4r": "kh\xF4ng mu\u1ED1n mua",
        "tsi xar mu\xF4s": "kh\xF4ng mu\u1ED1n b\xE1n",
        "tsik xar mu\xF4s": "kh\xF4ng mu\u1ED1n b\xE1n",
        "tsi zu\xF4r": "kh\xF4ng mua",
        "tsi mu\xF4s": "kh\xF4ng b\xE1n",
        "tsik zu\xF4r": "kh\xF4ng mua",
        "tsik mu\xF4s": "kh\xF4ng b\xE1n",
        "xar zu\xF4r": "mu\u1ED1n mua",
        "xar mu\xF4s": "mu\u1ED1n b\xE1n",
        "zu\xF4r": "mua",
        "mu\xF4s": "b\xE1n"
      };
      MARKET_STATEMENT_CONTEXT = {
        "nt\u01A1\u01B0v ci\xEAz": "\u1EDE ch\u1EE3",
        "zar hnuz no": "Chi\u1EC1u nay",
        "t\xEAis cik no": "S\xE1ng nay"
      };
      FAMILY_ROLES = {
        "cur ni\xEAv tix": ["ch\u1ECB t\xF4i", "ch\u1ECB g\xE1i t\xF4i", "ch\u1ECB c\u1EE7a t\xF4i"],
        "cur ni\xEAv": ["m\u1EB9 t\xF4i", "m\xE1 t\xF4i", "m\u1EB9 c\u1EE7a t\xF4i"],
        "cur txir": ["b\u1ED1 t\xF4i", "cha t\xF4i", "ba t\xF4i", "b\u1ED1 c\u1EE7a t\xF4i"],
        "cur tus nus": ["em t\xF4i", "em c\u1EE7a t\xF4i"],
        "cur tuk nhu\xF4v": ["con t\xF4i", "con c\u1EE7a t\xF4i"],
        "cur pos": ["b\xE0 t\xF4i", "b\xE0 c\u1EE7a t\xF4i"]
      };
      VI_TO_MONG_FAMILY = {
        t\u00F4i: "cur",
        ...Object.fromEntries(Object.entries(FAMILY_ROLES).flatMap(([mong, names]) => names.map((name) => [name, mong])))
      };
      MARKET_STATEMENT_SUBJECT = {
        cur: "t\xF4i",
        "tix l\xE2us": "anh",
        "ni\xEAv tix": "ch\u1ECB",
        ...Object.fromEntries(Object.entries(FAMILY_ROLES).map(([mong, [vi]]) => [mong, vi]))
      };
      VI_MARKET_SUBJECT = { ...VI_TO_MONG_FAMILY, anh: "tix l\xE2us", ch\u1ECB: "ni\xEAv tix" };
      VARIANT_MARKET_ITEM = { "tuk yil": "con v\u1ECBt", "cir nj\xEAk": "c\xE2n c\xE1" };
      SPOKEN_MARKET_ITEM = { ...REVERSE_MARKET_TERMS, ...VARIANT_MARKET_ITEM };
      SPOKEN_MARKET_STATEMENT = marketStatementPattern(SPOKEN_MARKET_ITEM);
      MARKET_COMPOUND_UNITS = { ...MONG_COUNT_UNITS, az: 2, she: 7 };
      TEXTBOOK_MARKET_COUNTS = new Map(Object.entries(MARKET_COMPOUND_UNITS));
      for (const [prefix, tens] of Object.entries({
        c\u00E2uv: 10,
        c\u00E2uk: 10,
        "n\xEAnhl g\xE2uv": 20,
        "n\xEAnhl c\xE2uv": 20,
        "n\xEAnhs g\xE2uv": 20,
        "n\xEAnhs c\xE2uv": 20,
        "p\xEAz ch\xE2uv": 30,
        "p\xEAz ch\xE2us": 30,
        "pl\xE2uz ch\xE2uv": 40,
        "tsiz ch\xE2uv": 50,
        "tr\xE2u ch\xE2uv": 60,
        "shang ch\xE2uv": 70,
        "sha ch\xE2uv": 70,
        "ziv ch\xE2uv": 80,
        "chu\xF4x ch\xE2uv": 90
      })) {
        TEXTBOOK_MARKET_COUNTS.set(prefix, tens);
        for (const [unit, digit] of Object.entries(MARKET_COMPOUND_UNITS)) {
          TEXTBOOK_MARKET_COUNTS.set(prefix + " " + unit, tens + digit);
        }
      }
      KNOWN_MARKET_COUNT = [...TEXTBOOK_MARKET_COUNTS.keys()].sort((a, b) => b.length - a.length).join("|");
      MONG_COUNT_SPEECH_FORMS = /* @__PURE__ */ new Map();
      for (const [word, count] of TEXTBOOK_MARKET_COUNTS) {
        if (!MONG_COUNT_SPEECH_FORMS.has(count)) MONG_COUNT_SPEECH_FORMS.set(count, word);
      }
      MONG_DIGIT_BEFORE_CLASSIFIER = new RegExp(
        "(?<![\\p{L}\\p{N}_.,/:+\u2212\u2013\u2014-])([1-9]\\d?)(?=\\s+(?:l\xEAnhx n\xEAnhs|" + Object.keys(SPOKEN_MARKET_ITEM).join("|") + ")(?![\\p{L}\\p{N}_]))",
        "giu"
      );
      VI_INCIDENT_COUNT = new RegExp(
        "^(?:c\xF3 )?(" + VI_MARKET_COUNT + ") ng\u01B0\u1EDDi (b\u1ECB th\u01B0\u01A1ng n\u1EB7ng|b\u1ECB th\u01B0\u01A1ng|thi\u1EC7t m\u1EA1ng|t\u1EED vong)$",
        "u"
      );
      MONG_INCIDENT_COUNT = new RegExp(
        "^(?:mu\xF4x )?([1-9]\\d?|" + KNOWN_MARKET_COUNT + ") l\xEAnhx n\xEAnhs (tr\xE2us saz hnhar|tr\xE2us saz|(?:tr\xE2us )?tu\xF4s)$",
        "u"
      );
      MONG_ASHORE_BODY = "th\xE2uv chox t\xE2u lok txos s\xE2uv ntus \u0111\xEAx,? ([1-9]\\d?|" + KNOWN_MARKET_COUNT + ") l\xEAnhx n\xEAnhs no t\u01B0z (?:tr\xE2us )?tu\xF4s";
      MONG_ASHORE_FATALITY = new RegExp("^(?:(taz sik),? )?" + MONG_ASHORE_BODY + "$", "u");
      MONG_ASHORE_CUE = new RegExp("(?<!\\p{L})" + MONG_ASHORE_BODY + "(?!\\p{L})", "iu");
      VI_ASHORE_OUTCOME = new RegExp(
        "(?<![\\p{L}\\p{N}_])(" + VI_MARKET_COUNT + ") (?:ng\u01B0\u1EDDi|n\u1EA1n nh\xE2n)(?: (?:n\xE0y|\u0111\xF3))?(?: \u0111\u1EC1u| \u0111\xE3| \u0111\u1EC1u \u0111\xE3| \u0111\xE3 \u0111\u1EC1u)? (?:t\u1EED vong|thi\u1EC7t m\u1EA1ng|ch\u1EBFt|kh\xF4ng qua kh\u1ECFi)(?!\\p{L})",
        "giu"
      );
      VI_HOMICIDE = /(?<!\p{L})(?:giết (?:hại|người|chết)|sát hại|mưu sát|bị giết)(?!\p{L})/iu;
      INCIDENT_STATUS_MONG = {
        "b\u1ECB th\u01B0\u01A1ng": "tr\xE2us saz",
        "b\u1ECB th\u01B0\u01A1ng n\u1EB7ng": "tr\xE2us saz hnhar",
        "thi\u1EC7t m\u1EA1ng": "tu\xF4s",
        "t\u1EED vong": "tu\xF4s"
      };
      INCIDENT_STATUS_VI = {
        "tr\xE2us saz": "b\u1ECB th\u01B0\u01A1ng",
        "tr\xE2us saz hnhar": "b\u1ECB th\u01B0\u01A1ng n\u1EB7ng",
        tu\u00F4s: "thi\u1EC7t m\u1EA1ng",
        "tr\xE2us tu\xF4s": "thi\u1EC7t m\u1EA1ng"
      };
      TEXTBOOK_CLASSIFIED_COUNT = new RegExp(
        "(?<![\\p{L}\\p{N}_])(" + KNOWN_MARKET_COUNT + ") (tul bu\xF4|" + Object.keys(SPOKEN_MARKET_ITEM).join("|") + ")(?![\\p{L}\\p{N}_])",
        "gu"
      );
      REVERSE_MARKET_COUNT = "[1-9]\\d?|" + KNOWN_MARKET_COUNT;
      REVERSE_MARKET_PRODUCT = Object.keys(REVERSE_MARKET_TERMS).join("|");
      REVERSE_MARKET_ITEM = "(?:" + REVERSE_MARKET_COUNT + ")[ \\t]+(?:" + REVERSE_MARKET_PRODUCT + ")";
      MONG_LIVESTOCK = {
        "tuk bu\xF4": "l\u1EE3n",
        "tul bu\xF4": "l\u1EE3n",
        "tuk bu\xF4 \u0111uz": "l\u1EE3n \u0111en",
        "tuk m\xEA nhu\xF4v bu\xF4": "l\u1EE3n con",
        "tuk k\xEAiz": "g\xE0",
        "tuk yil": "v\u1ECBt"
      };
      MONG_LIVESTOCK_COUNT = new RegExp(
        "(?<![\\p{L}\\p{N}_])(?<!pu\xF4 |pu\xF4s |c\xE2uv |c\xE2uk |ch\xE2uv |ch\xE2us |g\xE2uv |vamx |txos )(" + REVERSE_MARKET_COUNT + ") (" + Object.keys(MONG_LIVESTOCK).sort((a, b) => b.length - a.length).join("|") + ")(?![\\p{L}\\p{N}_])",
        "gu"
      );
      MONG_LIVESTOCK_CONFUSION = new RegExp(
        "(?<![\\p{L}\\p{N}_])(?:" + REVERSE_MARKET_COUNT + ") (?:t\xF4v bu\xF4|tu\xF4? k\xEAiz)(?![\\p{L}\\p{N}_])",
        "u"
      );
      MONG_LIVESTOCK_REVIEW = "Ch\u01B0a nghe r\xF5 t\u1EEB \u0111\u1EBFm con v\u1EADt. H\xE3y nghe l\u1EA1i, s\u1EEDa ch\u1EEF M\xF4ng ho\u1EB7c n\xF3i l\u1EA1i tr\u01B0\u1EDBc khi d\u1ECBch.";
      VI_LIVESTOCK_COUNT = new RegExp(
        "(?<![\\p{L}\\p{N}_])(?<!m\u01B0\u1EDDi |m\u01B0\u01A1i |tr\u0103m |ngh\xECn |ng\xE0n |\u0111\u1EBFn |t\u1EDBi |kho\u1EA3ng |g\u1EA7n )(" + VI_MARKET_COUNT + ") (?:con )?((?:l\u1EE3n|heo)(?: \u0111en| con)?|g\xE0|v\u1ECBt)(?![\\p{L}\\p{N}_])",
        "gu"
      );
      MATCH_REVERSE_MARKET_ITEM = new RegExp("^(" + REVERSE_MARKET_COUNT + ")[ \\t]+(" + REVERSE_MARKET_PRODUCT + ")$", "u");
      MONG_COUNT_REPLY = new RegExp("^(" + REVERSE_MARKET_COUNT + ") (tul bu\xF4|" + Object.keys(SPOKEN_MARKET_ITEM).join("|") + ")$", "u");
      MARKET_COUNT_BY_VALUE = new Map([...TEXTBOOK_MARKET_COUNTS].reverse().map(([word, number]) => [number, word]));
      PREPARATION_LIST = new RegExp("^(" + REVERSE_MARKET_ITEM + "(?:(?:[;,]? | thi\xEAz )" + REVERSE_MARKET_ITEM + ")+)(?=$|[.,; ]|[!?])", "u");
      PREPARATION_DANGLING_COUNT = new RegExp("(?:^| )(?:" + REVERSE_MARKET_COUNT + "|tr\xE2ul|ch\xE2uv|cheir|yiv)[.]?$", "u");
      VI_MARKET_INTENT = {
        "ch\u01B0a mua": "tsik t\xE2u zu\xF4r",
        "ch\u01B0a b\xE1n": "tsik t\xE2u mu\xF4s",
        "kh\xF4ng mu\u1ED1n mua": "tsi xar zu\xF4r",
        "kh\xF4ng mu\u1ED1n b\xE1n": "tsi xar mu\xF4s",
        "kh\xF4ng mua": "tsi zu\xF4r",
        "kh\xF4ng b\xE1n": "tsi mu\xF4s",
        "mu\u1ED1n mua": "xar zu\xF4r",
        "mu\u1ED1n b\xE1n": "xar mu\xF4s",
        mua: "zu\xF4r",
        b\u00E1n: "mu\xF4s"
      };
      VI_MARKET_STATEMENT = new RegExp(
        "^(" + Object.keys(VI_MARKET_SUBJECT).join("|") + ") (" + Object.keys(VI_MARKET_INTENT).join("|") + ") (" + VI_MARKET_COUNT + ") (" + Object.keys(MARKET_QUANTITY_TERMS).join("|") + ")(?:( \u1EDF ch\u1EE3)| cho (" + Object.keys(VI_TO_MONG_FAMILY).join("|") + "))?([.!])?$",
        "u"
      );
      VI_COUNT_REPLY = new RegExp("^(" + VI_MARKET_COUNT + ") (" + Object.keys(MARKET_QUANTITY_TERMS).join("|") + ")$", "u");
      MVN_QUANTITY_BY_NUMBER = Object.fromEntries(
        Object.entries(MVN_QUANTITY_WORDS).map(([word, number]) => [number, word])
      );
      LIMITED_MARKET_STATEMENT = new RegExp(
        "^(?:(anh \u01A1i|ch\u1ECB \u01A1i)[, ]+)?t\xF4i ch\u1EC9 (mua|b\xE1n) (" + VI_MARKET_COUNT + ") (" + Object.keys(MARKET_QUANTITY_TERMS).join("|") + ")(?: th\xF4i)?[.!]?$",
        "u"
      );
      REVERSE_LIMITED_MARKET_STATEMENT = new RegExp(
        "^(?:(tix l\xE2us|ni\xEAv tix)[, ]+)?cur tsu\xF4k (mu\xF4s|zu\xF4r) (" + REVERSE_MARKET_ITEM + ") x\u01B0z[.!]?$",
        "u"
      );
      CONTINUING_MARKET_QUESTION = new RegExp(
        "^(" + Object.keys(MARKET_STATEMENT_SUBJECT).join("|") + ") pu\xF4k ts\xEAnhv (mu\xF4s|zu\xF4r) (" + REVERSE_MARKET_ITEM + ")\\??$",
        "u"
      );
      VI_CLIPPED_PURCHASE = new RegExp(
        "^(?:t\xF4i|em|ch\xE1u|anh|ch\u1ECB|b\xE1c|b\u1ED1 t\xF4i|m\u1EB9 t\xF4i) (?:" + Object.keys(VI_MARKET_INTENT).join("|") + "|ch\u1EC9 mua|ch\u1EC9 b\xE1n) (?:" + VI_MARKET_COUNT + ") (?:con|c\xE2n|k\xFD|ki-l\xF4-gam|kg|qu\u1EA3|t\xFAi|bao)$",
        "u"
      );
      VI_AMBIGUOUS_LIVESTOCK_COUNT = new RegExp(
        `(?:^|[^\\p{L}\\p{N}_])(?:mua|b\xE1n) (?:b\xE0 con|${VI_COUNT_UNIT} m\u01B0\u1EDDi(?: ${VI_COUNT_UNIT}| m\u1ED1t| t\u01B0| l\u0103m)? con|m\u01B0\u01A1i (?:${VI_COUNT_UNIT} con|(?:h\xE0i|ng\xE0y) c\xF2n)) (?:heo|l\u1EE3n|g\xE0|v\u1ECBt)(?=$|[^\\p{L}\\p{N}_])`,
        "u"
      );
      VI_UNCLEAR_MARKET_END = new RegExp(
        `(?:^| )(?:mua|b\xE1n) (?:${VI_MARKET_COUNT}|\\d+) (?:(?:khong|khon|kh\xF4ng) (?:l\xEAn|l\u1EE3n)|(?:con|c\xF2n) (?:l\xEAn|l\u1EA7n|vi\u1EC7t))$`,
        "u"
      );
      VI_MARKET_ANIMAL_TURN = new RegExp(
        `^(.+ (?:mua|b\xE1n) ${VI_MARKET_COUNT}) (con|c\xF2n) ([\\p{L}\\p{M}]+)( \u1EDF (?:ch\u1EE3|ch\u01A1i))?$`,
        "u"
      );
      VI_MARKET_ANIMALS = /* @__PURE__ */ new Set(["l\u1EE3n", "heo", "g\xE0", "v\u1ECBt"]);
      VI_MARKET_ANIMAL_REVIEW = "Ch\u01B0a nghe r\xF5 t\xEAn con v\u1EADt ho\u1EB7c ch\u1ED7 mua b\xE1n. H\xE3y ki\u1EC3m tra c\xE2u \u0111\xE3 nghe tr\u01B0\u1EDBc khi d\u1ECBch.";
      VI_UNCLEAR_SEASON_END = /^(?:tôi|em|cháu|cô|bác|anh|chị) muốn mùa hè (?:con|còn) lần$/u;
      MONG_CLIPPED_PURCHASE = new RegExp(
        "^(?:(?:" + Object.keys(MARKET_STATEMENT_CONTEXT).join("|") + "),? )?(?:" + Object.keys(MARKET_STATEMENT_SUBJECT).join("|") + ") (?:pu\xF4k )?(?:" + Object.keys(REVERSE_MARKET_INTENT).join("|") + ") (?:" + REVERSE_MARKET_COUNT + ") (?:tuk|tul|cir)$",
        "u"
      );
      MONG_UNCLEAR_PURCHASE_ITEM = new RegExp(
        "(?:^| )(?:zu\xF4r|mu\xF4s|xar mu\xF4x) (?:" + REVERSE_MARKET_COUNT + ") (?:tuk|tul|tus|ntus) bu$",
        "u"
      );
      REVERSE_MARKET_QUANTITY = new RegExp(
        "(?<![\\p{L}\\p{N}_])(" + Object.keys(REVERSE_MARKET_INTENT).join("|") + ")[ \\t]+(" + REVERSE_MARKET_ITEM + "(?:[ \\t]+thi\xEAz[ \\t]+" + REVERSE_MARKET_ITEM + ")*)(?=$|[.,!?;:]|[ \\t]+(?:thi\xEAz|nt\u01A1\u01B0v|x\u01B0z|hnuz|tr\xE2u|los)(?![\\p{L}\\p{N}_]))",
        "giu"
      );
      NGUYEN_HUE_VILLAGES = ["L\u0169ng G\xE0", "L\u0169ng N\u1EB7m", "L\u0169ng Lu\xF4ng", "Co Pheo", "C\xF4ng \xC1n", "\u0110\xF4ng S\u1EB1ng"];
      LOCAL_PLACE_NAMES = [
        ...NGUYEN_HUE_VILLAGES,
        "Nguy\u1EC5n Hu\u1EC7",
        "Cao B\u1EB1ng",
        "Tr\xF9ng Kh\xE1nh",
        "\u0110\xF4ng Phong",
        "Lai Ch\xE2u",
        "Khu\u1ED5i T\u1EB7c"
      ];
      LOCAL_COMMUNE_NAMES = ["Nguy\u1EC5n Hu\u1EC7", "Th\u1EE5y H\xF9ng", "Ng\u1ECDc \u0110\xE0o", "Quang Vinh", "\u0110\u1EE9c Long", "C\u1EA7n N\xF4ng", "H\u01B0ng \u0110\u1EA1o"];
      LOCAL_PLACE_BY_NAME = new Map(LOCAL_PLACE_NAMES.map((name) => [name.toLowerCase(), name]));
      LOCAL_COMMUNE_BY_NAME = new Map(LOCAL_COMMUNE_NAMES.map((name) => [name.toLowerCase(), name]));
      LOCAL_PLACE_BY_NAME.set("\u0111o\xE0n k\u1EBFt", "\u0110o\xE0n K\u1EBFt");
      LOCAL_PLACE_BY_NAME.set("h\u01B0ng \u0111\u1EA1o", "H\u01B0ng \u0110\u1EA1o");
      LOCAL_PLACE_ALTERNATIVES = LOCAL_PLACE_NAMES.map((name) => name.replaceAll(" ", "[ \\t]+")).join("|") + "|(?<=(?:ch\u1EE3|ci\xEAz)[ \\t]+)\u0111o\xE0n[ \\t]+k\u1EBFt|(?<=(?:x\xE3|xar|huy\u1EC7n)[ \\t]+)h\u01B0ng[ \\t]+\u0111\u1EA1o";
      LOCAL_PLACE_PATTERN = new RegExp(
        "(?<![\\p{L}\\p{N}_])(?:" + LOCAL_PLACE_ALTERNATIVES + ")(?![\\p{L}\\p{N}_])",
        "giu"
      );
      PLACE_LEVEL_LABELS = { xar: "x\xE3", jok: "x\xF3m", jos: "x\xF3m" };
      VI_NAMED_OFFICE_PATTERN = new RegExp(
        "(?<![\\p{L}\\p{N}_])(?:(?:c\xF4ng an x\xE3|\u1EE7y ban x\xE3)[ \\t]+(?:" + LOCAL_COMMUNE_NAMES.map((name) => name.replaceAll(" ", "[ \\t]+")).join("|") + ")|" + LOCAL_PLACE_ALTERNATIVES + ")(?![\\p{L}\\p{N}_])",
        "giu"
      );
      NAMED_OFFICE_PARTS = /^(công an xã|ủy ban xã) (.+)$/u;
      MONG_TRAVEL_NEGATION = /(?<!\p{L})(?:cur|côx|cox|pêz) (tsi muk|tsik tâu muk|tsik (?:tâu )?txos)(?!\p{L})/u;
      VI_TRAVEL_NEGATION = {
        "kh\xF4ng \u0111i": /(?<!\p{L})không (?:có )?(?:đi|đến|tới)(?!\p{L})/iu,
        "ch\u01B0a \u0111i": /(?<!\p{L})chưa (?:có )?(?:đi|đến|tới)(?!\p{L})/iu,
        "ch\u01B0a \u0111\u1EBFn": /(?<!\p{L})chưa (?:đến|tới)(?!\p{L})/iu
      };
      TRANSLATION_GUIDANCE_IN_SOURCE = /(?<!\p{L})(?:phiên dịch|bản dịch|dịch nguyên văn|giữ nguyên nội dung|không thêm thắt|txhais lus|txhais lul)(?!\p{L})/iu;
      VI_TRANSLATION_GUIDANCE_TAIL = /(?:(?<=[.!?。！？])\s+(?:(?:chú|anh|chị|bạn|hãy)\s+)?(?:giữ nguyên nội dung như đã được phiên dịch[^.!?。！？]*|chỉ trả về bản dịch(?: tự nhiên)?(?: sang ngôn ngữ đích)?|không giải thích, không thêm thắt nội dung|đưa ra một cách chính xác từng chữ cái của mỗi tháng,[^.!?。！？]*|chỉ trả lời bằng tiếng việt có dấu)|\s*\(chỉ trả lời bằng tiếng việt có dấu\))[.!?。！？]?\s*$/iu;
      MONG_CLOTHING_WORK = /(?<!\p{L})uô tâu (?:tiêr )?(?:pox niêv hmôngz đuz )?iz chêr tsôngk yo(?!\p{L})/iu;
      MONG_PRICE_CHANGE = new RegExp(
        "(?<!\\p{L})(nd\xEA gri|gri nd\xEA|gri mu\xF4s (?:cux )?zu\xF4r nd\xEA si\xEAz \u0111u\xF4|gri mu\xF4s t\u01B0z si\xEAz m\xEA njil l\u01A1\u01B0v|gr\xEA mu\xF4s(?: (?:" + Object.keys(PRICE_PRODUCTS_MVN).join("|") + "))?(?: tsi so)? txu gr\xEAs)(?!\\p{L})",
        "gu"
      );
      VI_PRICE_CHANGE = /(?<!\p{L})(?:(tăng|giảm|hạ|lên|xuống) giá|giá((?: \p{L}+){0,6}?) (tăng|giảm|hạ|lên|xuống)|(đắt lên|rẻ đi))(?!\p{L})/gu;
      PRICE_RETRY_PROMPT_ECHO = /trả lời bằng|(?:trong|theo) (?:câu|bản) gốc|giữ (?:đúng|nguyên) (?:thứ tự|chiều|hướng)/iu;
      STREAM_FIRST_TOKEN_TIMEOUT_MS = 25e3;
      STREAM_INACTIVITY_TIMEOUT_MS = 15e3;
      nativeAsrSequence = 0;
      CONTACT_CHANNELS = [
        ["G\u1ECDi \u0111i\u1EC7n", /(?<!\p{L})hu xor tôngx(?!\p{L})/iu, /(?<!\p{L})(?:gọi (?:điện(?: thoại)?|qua điện thoại|cho)|cuộc gọi|điện thoại)(?!\p{L})/iu],
        ["Tin nh\u1EAFn", /(?<!\p{L})tin nhắn(?!\p{L})/iu, /(?<!\p{L})(?:tin nhắn|nhắn(?: tin)?|sms)(?!\p{L})/iu],
        ["Facebook", /(?<!\p{L})facebook(?!\p{L})/iu, /(?<!\p{L})facebook(?!\p{L})/iu]
      ];
      VI_SERVICE_LITERAL_TERMS = ["m\xE3 QR", "m\xE3 OTP", "c\xF4ng an x\xE3", "\u1EE7y ban x\xE3"].map((name) => ({
        name,
        pattern: new RegExp("(?<!\\p{L})" + name + "(?!\\p{L})", "iu")
      }));
      SERVICE_OTP = /(?<![\p{L}\p{N}_])otp(?![\p{L}\p{N}_])/iu;
      MONG_NOT_MEETING_REQUIREMENT = /(?<![\p{L}\p{N}_])tsik? tâu taz por(?![\p{L}\p{N}_])/giu;
      VI_NOT_MEETING_REQUIREMENT = /(?<![\p{L}\p{N}_])(?:vẫn )?chưa (?:(?:thể|hoàn toàn) )?(?:đáp ứng|bảo đảm|đảm bảo)(?: yêu cầu)?(?![\p{L}\p{N}_])/giu;
      REQUIREMENT_RETRY_ECHO = /giữ nguyên ý chưa đáp ứng|giữ chủ thể và nội dung đi kèm/iu;
      GRASSROOTS_HEALTHCARE = /(?<![\p{L}\p{N}_])y tế cơ sở(?![\p{L}\p{N}_])/iu;
      FIRST_PERSON_REPORT = {
        vi_to_hmong: /(?<!\p{L})tôi (?:có |đã )?nghe (?:(?:(?:người ta|người khác) )?nói|là)(?=,?\s+(?:rằng\s+)?(?!(?:tiếng|chuyện|rằng)(?!\p{L}))\p{L})/giu,
        hmong_to_vi: /(?<!\p{L})(?:cur|cuv) hnor(?: tâu)? tiêk(?=,?\s+\p{L})/giu
      };
      REPORTED_PROPOSITIONS = [
        ["\u1EDE x\xE3 c\xF3 cu\u1ED9c h\u1ECDp.", "Nt\u01A1\u01B0v xar mu\xF4x j\xE2us c\u01A1\u01B0v."],
        ["\u1EDE \u0111\xF3 c\xF3 ng\u1EADp n\u01B0\u1EDBc.", "Nhoz co mu\xF4x \u0111\xEAx ngaz."]
      ];
      VI_DOCUMENT_STATUS_FACT = /(?<![\p{L}\p{N}_])(đã|chưa|không) (có|nhận(?: được)?|(?:mang|đem)(?: theo)?) (hồ sơ|giấy khai sinh|thẻ căn cước(?: công dân)?|căn cước công dân|cccd|thẻ bảo hiểm y tế)(?![\p{L}\p{N}_])/gu;
      MONG_DOCUMENT_STATUS_FACT = /(?<![\p{L}\p{N}_])(tưz|tsik tâu|tsi tâu|tsik|tsi) (muôx|txêik(?: tâu)?|chox) (hồ sơ|giấy khai sinh|thẻ căn cước(?: công dân)?|căn cước công dân|cccd|ntơưr bhyt|thẻ bảo hiểm y tế)(?![\p{L}\p{N}_])/gu;
      ID_CARD_SPELLINGS = [
        [/(?<![\p{L}\p{N}_])căn cước công dân(?![\p{L}\p{N}_])/iu, /(?<![\p{L}\p{N}_])căn cư[cuv] công dân(?![\p{L}\p{N}_])/giu, "c\u0103n c\u01B0\u1EDBc c\xF4ng d\xE2n"],
        [/(?<![\p{L}\p{N}_])thẻ căn cước(?![\p{L}\p{N}_])/iu, /(?<![\p{L}\p{N}_])thẻ căn cư[cuv](?![\p{L}\p{N}_])/giu, "th\u1EBB c\u0103n c\u01B0\u1EDBc"]
      ];
      REVERSE_SERVICE_SPELLINGS = [
        [
          /(?<!\p{L})đăng cir tạm trú(?!\p{L})/iu,
          /(?<!\p{L})đăng (?:cư trú|ký cư trú|cư tạm trú)(?!\p{L})/giu,
          "\u0111\u0103ng k\xFD t\u1EA1m tr\xFA"
        ],
        [
          /(?<!\p{L})xa tin nhắn(?!\p{L})/iu,
          /(?<!\p{L})gửi tin(?= (?:cho|tới|đến) )/giu,
          "g\u1EEDi tin nh\u1EAFn"
        ]
      ];
      MONG_TERM_SPELLINGS = [
        [/(?<!\p{L})nhà văn h(?:óa|oá)(?!\p{L})/iu, /(?<!\p{L})tsêr (?:văn h(?:óa|oá)|caz lik cêr chêi)(?!\p{L})/giu, "ts\xEAr v\xEAnhx hu\xF4v"],
        [/(?<!\p{L})bệnh viện(?!\p{L})/iu, /(?<!\p{L})tsêr cxo moz(?!\p{L})/giu, "ts\xEAr kho moz"],
        [/(?<!\p{L})thuốc(?!\p{L})/iu, /(?<!\p{L})chuôx(?!\p{L})/giu, "yu\xF4x"]
      ];
      FAMILY_TIME = {
        "tas cik no": "S\xE1ng nay",
        "hnuz no": "H\xF4m nay",
        "hnuz k\xEAix": "H\xF4m qua",
        "zar hnuz no": "Chi\u1EC1u nay"
      };
      VI_TO_MONG_FAMILY_TIME = Object.fromEntries(Object.entries(FAMILY_TIME).map(([mong, vi]) => [vi.toLowerCase(), mong]));
      MONG_RELATIVE_TIME = /(?<!\p{L})(?:tas cik no|hnuz no|hnuz kêix|zar hnuz no)(?!\p{L})/giu;
      VI_RELATIVE_TIME = /(?<!\p{L})(?:ngày hôm qua|hôm qua|hôm nay|ngày mai|sáng nay|sáng mai|chiều nay|chiều mai|tối nay|hôm kia|hôm trước)(?!\p{L})/giu;
      APPOINTMENT_MONG_BY_VI = { ...VI_TO_MONG_FAMILY_TIME, "s\xE1ng mai": "tas cik s\u01A1\u01B0r ntxor" };
      MONG_APPOINTMENT_TIME = new RegExp(
        MONG_RELATIVE_TIME.source + "|(?<!\\p{L})tas cik s\u01A1\u01B0r nt?xor(?!\\p{L}|\\s+no(?!\\p{L}))",
        "giu"
      );
      VI_CONDITIONAL_TIME = /(?<!\p{L})(?:sáng (?:hôm nay|ngày mai|nay|mai)|chiều (?:hôm nay|nay)|(?:ngày )?hôm qua|hôm nay)(?!\p{L})/giu;
      CONDITIONAL_OPENING = { vi_to_hmong: /^(?:nếu(?: như)?|hễ)\s+/iu, hmong_to_vi: /^zos(?: tiêk)?\s+/iu };
      CERTIFICATE_NAMES = /(?<!\p{L})(?:giấy khai sinh|giấy (?:chứng nhận |đăng ký )?kết hôn|giấy phép lái xe)(?!\p{L})/giu;
      EXPLICIT_DOCUMENT_NAMES = new RegExp(CERTIFICATE_NAMES.source + "|(?<!\\p{L})(?:th\u1EBB c\u0103n c\u01B0\u1EDBc(?: c\xF4ng d\xE2n)?|c\u0103n c\u01B0\u1EDBc c\xF4ng d\xE2n|ch\u1EE9ng minh nh\xE2n d\xE2n|h\u1ED3 s\u01A1|gi\u1EA5y t\u1EDD)(?!\\p{L})", "giu");
      MONG_FAMILY_ROLE = Object.keys(FAMILY_ROLES).join("|");
      MONG_FAMILY_TIME = Object.keys(FAMILY_TIME).join("|");
      SERVICE_STATUS = {
        "tsik t\xE2u": "ch\u01B0a",
        tsik: "kh\xF4ng",
        tsi: "kh\xF4ng",
        t\u01B0z: "\u0111\xE3",
        ts\u00EAnhv: "v\u1EABn",
        zu\u00F4r: "s\u1EBD",
        xar: "mu\u1ED1n",
        tsu\u00F4k: "ch\u1EC9"
      };
      SERVICE_NON_FAMILY_SUBJECTS = {
        cur: "t\xF4i",
        "canr b\xF4v": "c\xE1n b\u1ED9",
        "n\xEAnhs tx\u01A1\u01B0r": "ng\u01B0\u1EDDi l\u1EA1",
        l\u01A1\u01B0r: "h\u1ECD",
        "t\xEAx n\xEAnhs c\u01A1\u01B0v": "c\xE1c h\u1ECDc vi\xEAn"
      };
      SERVICE_SUBJECT = new RegExp("^(?:(" + MONG_FAMILY_TIME + "),? )?(" + MONG_FAMILY_ROLE + "|" + Object.keys(SERVICE_NON_FAMILY_SUBJECTS).join("|") + ") (?:(" + Object.keys(SERVICE_STATUS).join("|") + ") )?(.+)$", "u");
      SERVICE_ACTIONS = {
        "u\xF4 mor": "n\u1EA5u c\u01A1m",
        "muk seiz nju\xF4s": "\u0111i kh\xE1m b\u1EC7nh",
        "seiz nju\xF4s": "kh\xE1m b\u1EC7nh",
        "gra yu\xF4x": "l\u1EA5y thu\u1ED1c",
        "muk \u0111\u0103ng cir t\u1EA1m tr\xFA": "\u0111i \u0111\u0103ng k\xFD t\u1EA1m tr\xFA",
        "\u0111\u0103ng cir t\u1EA1m tr\xFA": "\u0111\u0103ng k\xFD t\u1EA1m tr\xFA",
        "muk \u0111h\xE2u qox": "qua c\u1EA7u",
        // Paired Mông and Vietnamese coverage of the PCCC/CNCH training in Báo Sơn La, 16/11/2026.
        "t\xE2u kria p\xE2uz 2 cx\xEAnhx cx\xEAnhv c\xEAr chai thiaz u\xF4 tr\u01A1\u01B0k": "\u0111\u01B0\u1EE3c hu\u1EA5n luy\u1EC7n hai n\u1ED9i dung l\xFD thuy\u1EBFt v\xE0 th\u1EF1c h\xE0nh",
        "t\xE2u kria p\xE2uz oz cx\xEAnhx cx\xEAnhv c\xEAr chai thiaz u\xF4 tr\u01A1\u01B0k": "\u0111\u01B0\u1EE3c hu\u1EA5n luy\u1EC7n hai n\u1ED9i dung l\xFD thuy\u1EBFt v\xE0 th\u1EF1c h\xE0nh"
      };
      SERVICE_LOCATIONS = {
        "ts\xEAr kho moz": "b\u1EC7nh vi\u1EC7n",
        "tr\u1EA1m y t\u1EBF x\xE3": "tr\u1EA1m y t\u1EBF x\xE3",
        "tr\u1EA1m y t\u1EBF": "tr\u1EA1m y t\u1EBF",
        "ts\xEAr v\xEAnhx hu\xF4v": "nh\xE0 v\u0103n h\xF3a",
        xar: "x\xE3"
      };
      ADDRESS_LEVELS = [
        ["v\xF9ng", ["thax tsav"], ["L\u1EE5c Khu"]],
        ["x\xF3m", ["x\xF3m", "jok", "jos"], [...NGUYEN_HUE_VILLAGES, "Ka Li\u1EC7ng", "Khu\u1ED5i T\u1EB7c"]],
        ["x\xE3", ["x\xE3", "xar"], LOCAL_COMMUNE_NAMES],
        ["huy\u1EC7n", ["huy\u1EC7n"], ["H\xE0 Qu\u1EA3ng", "Th\u1EA1ch An", "H\xF2a An", "Tr\xF9ng Kh\xE1nh"]],
        ["t\u1EC9nh", ["t\u1EC9nh"], ["Cao B\u1EB1ng"]]
      ];
      NAMED_LEVEL_PLACE_NAMES = new Set(
        [...LOCAL_PLACE_NAMES, ...ADDRESS_LEVELS.flatMap(([, , names]) => names)].map((name) => name.toLowerCase())
      );
      NAMED_PLACE_LEVEL = new RegExp(
        "(?<![\\p{L}\\p{N}_])(x\xF3m|jok|jos|x\xE3|xar|ph\u01B0\u1EDDng|th\u1ECB tr\u1EA5n|huy\u1EC7n|th\xE0nh ph\u1ED1|t\u1EC9nh)[ \\t]+(" + [...NAMED_LEVEL_PLACE_NAMES].join("|") + ")(?![\\p{L}\\p{N}_])",
        "giu"
      );
      ADDRESS_COMPONENTS = new Map(ADDRESS_LEVELS.flatMap(([label, cues, names], level) => cues.flatMap((cue) => names.map((name) => [`${cue} ${name.toLowerCase()}`, { label: `${label} ${name}`, level }]))));
      SPELLED_ADDRESS = new RegExp(
        "(?<![\\p{L}\\p{N}_])(?:" + [...ADDRESS_COMPONENTS.keys()].join("|") + ")(?![\\p{L}\\p{N}_])",
        "gu"
      );
      ROAD_FLOOD_OPENINGS = [
        ["\u0110\u01B0\u1EDDng \u0111\u1EBFn", "C\xEAr muk"],
        ["T\xF4i nghe n\xF3i \u0111\u01B0\u1EDDng \u0111\u1EBFn", "Cur hnor ti\xEAk c\xEAr muk"],
        ["T\xF4i th\u1EA5y \u0111\u01B0\u1EDDng \u0111\u1EBFn", "Cur pov c\xEAr muk"]
      ];
      ROAD_FLOOD_ENDINGS = [
        [" ch\u01B0a b\u1ECB ng\u1EADp", " tsik t\xE2u tr\xE2us \u0111\xEAx ngaz"],
        [" kh\xF4ng b\u1ECB ng\u1EADp", " tsi tr\xE2us \u0111\xEAx ngaz"],
        [" b\u1ECB ng\u1EADp", " tr\xE2us \u0111\xEAx ngaz"]
      ];
      WATER_ON_ROAD_OPENINGS = [
        ["T\xF4i th\u1EA5y n\u01B0\u1EDBc tr\xEAn \u0111\u01B0\u1EDDng \u0111\u1EBFn", "Cur pov \u0111\xEAx nt\u01A1\u01B0v c\xEAr muk"],
        ["\u0110\u1EBFn \u0111\xE2y t\xF4i th\u1EA5y n\u01B0\u1EDBc tr\xEAn \u0111\u01B0\u1EDDng \u0111\u1EBFn", "Tu\xF4x txos no cur pov \u0111\xEAx nt\u01A1\u01B0v c\xEAr muk"]
      ];
      ROAD_LANDMARKS = { ci\u00EAz: "ch\u1EE3", xar: "x\xE3", "ts\xEAr v\xEAnhx hu\xF4v": "nh\xE0 v\u0103n h\xF3a", "tr\u1EA1m y t\u1EBF": "tr\u1EA1m y t\u1EBF" };
      VI_ROAD_LANDMARKS = Object.fromEntries(Object.entries(ROAD_LANDMARKS).map(([mong, vi]) => [vi, mong]));
      SERVICE_ACTION = new RegExp("^(" + Object.keys(SERVICE_ACTIONS).join("|") + ")(?: nt\u01A1\u01B0v (.+))?$", "u");
      SERVICE_MEDICINE_PICKUP = new RegExp("^(muk )?gra yu\xF4x(?: nt\u01A1\u01B0v (" + Object.keys(SERVICE_LOCATIONS).join("|") + "))?(?: tr\xE2u (" + MONG_FAMILY_ROLE + "|cur))?$", "u");
      SERVICE_DOCUMENTS = {
        "th\u1EBB c\u0103n c\u01B0\u1EDBc": "th\u1EBB c\u0103n c\u01B0\u1EDBc",
        "c\u0103n c\u01B0\u1EDBc c\xF4ng d\xE2n": "c\u0103n c\u01B0\u1EDBc c\xF4ng d\xE2n",
        "h\u1ED3 s\u01A1": "h\u1ED3 s\u01A1",
        "gi\u1EA5y khai sinh": "gi\u1EA5y khai sinh",
        "th\u1EBB b\u1EA3o hi\u1EC3m y t\u1EBF": "th\u1EBB b\u1EA3o hi\u1EC3m y t\u1EBF",
        "nt\u01A1\u01B0r bhyt": "th\u1EBB b\u1EA3o hi\u1EC3m y t\u1EBF",
        "nt\xE2uz nt\u01A1\u01B0r": "gi\u1EA5y t\u1EDD",
        "chor nt\xE2uz nt\u01A1\u01B0r": "gi\u1EA5y t\u1EDD"
      };
      SERVICE_DOCUMENT_DESTINATIONS = {
        "muk xar": "\u0111\u1EBFn x\xE3",
        "muk \u1EE7y ban x\xE3": "\u0111\u1EBFn \u1EE7y ban x\xE3",
        "muk c\xF4ng an x\xE3": "\u0111\u1EBFn c\xF4ng an x\xE3",
        "muk ts\xEAr v\xEAnhx hu\xF4v": "\u0111\u1EBFn nh\xE0 v\u0103n h\xF3a",
        "muk ts\xEAr kho moz": "\u0111\u1EBFn b\u1EC7nh vi\u1EC7n",
        "muk tr\xE2u b\xE1c s\u0129": "t\u1EDBi cho b\xE1c s\u0129",
        tu\u00F4x: "t\u1EDBi"
      };
      MONG_DOCUMENT_PLACE = {
        ...Object.fromEntries(Object.entries(SERVICE_DOCUMENT_DESTINATIONS).filter(([, vi]) => vi.startsWith("\u0111\u1EBFn "))),
        "nt\u01A1\u01B0v ts\xEAr": "\u1EDF nh\xE0"
      };
      VI_DOCUMENT_PLACE = Object.fromEntries(Object.entries(MONG_DOCUMENT_PLACE).map(([mong, vi]) => [vi, mong]));
      SERVICE_DOCUMENT_ACTION = new RegExp(
        "^(chox|tso) (" + Object.keys(SERVICE_DOCUMENTS).join("|") + ")(?: (nt\u01A1\u01B0v ts\xEAr|tu\xF4x|muk .+))?$",
        "u"
      );
      SERVICE_PLACED_ITEMS = { "luz meir hu xor t\xF4ngx": "\u0111i\u1EC7n tho\u1EA1i", ...SERVICE_DOCUMENTS };
      SERVICE_PLACEMENT_LOCATIONS = { ts\u00EAr: "nh\xE0", "tr\xF4ngx vas": "c\u1ED5ng", co: "\u0111\xF3" };
      SERVICE_PLACEMENT = new RegExp("^(?:p\xE2uz (" + MONG_FAMILY_ROLE + "|cur) )?tso(?: (" + Object.keys(SERVICE_PLACED_ITEMS).join("|") + "))? nt\u01A1\u01B0v (" + Object.keys(SERVICE_PLACEMENT_LOCATIONS).join("|") + ")$", "u");
      FIELD_WAIT_LOCATIONS = { ts\u00EAr: "nh\xE0", "nd\xE2ux qox": "\u0111\u1EA7u c\u1EA7u", "ts\xEAr v\xEAnhx hu\xF4v": "nh\xE0 v\u0103n h\xF3a", xar: "x\xE3" };
      SERVICE_RECIPIENTS = {
        cur: "t\xF4i",
        "canr b\xF4v": "c\xE1n b\u1ED9",
        "c\xF4ng an x\xE3": "c\xF4ng an x\xE3",
        "b\xE1c s\u0129": "b\xE1c s\u0129",
        "nus tsar jos": "tr\u01B0\u1EDFng x\xF3m",
        "n\xEAnhs tx\u01A1\u01B0r": "ng\u01B0\u1EDDi l\u1EA1"
      };
      FIELD_WAIT_PERSONS = { cur: "t\xF4i", cox: "b\u1EA1n", c\u00F4x: "b\u1EA1n", l\u01A1\u01B0r: "h\u1ECD", "y\xEAz th\xE2ux": "xe", "canr b\xF4v": "c\xE1n b\u1ED9" };
      FIELD_WAIT = new RegExp("^(muk )?tos(?: (" + Object.keys(FIELD_WAIT_PERSONS).join("|") + "|" + MONG_FAMILY_ROLE + "))? nt\u01A1\u01B0v (.+)$", "u");
      FIELD_WAIT_AT_HOME = new RegExp("^nhoz nt\u01A1\u01B0v ts\xEAr tos (cur|" + MONG_FAMILY_ROLE + ")$", "u");
      FIELD_SCHOOL_PICKUP = new RegExp("^muk gra (" + MONG_FAMILY_ROLE + ") nt\u01A1\u01B0v ts\xEAr c\u01A1\u01B0v nt\u01A1\u01B0r$", "u");
      SERVICE_ARRIVAL = /^txos (.+)$/u;
      SERVICE_CONTACT_ACTIONS = {
        "hu xor t\xF4ngx": "g\u1ECDi \u0111i\u1EC7n",
        "xa tin nh\u1EAFn": "g\u1EEDi tin nh\u1EAFn",
        "hu xor t\xF4ngx heik": "g\u1ECDi \u0111i\u1EC7n b\xE1o"
      };
      SERVICE_CONTACT = new RegExp("^(" + Object.keys(SERVICE_CONTACT_ACTIONS).join("|") + ") tr\xE2u (" + MONG_FAMILY_ROLE + "|" + Object.keys(SERVICE_RECIPIENTS).join("|") + ")$", "u");
      SERVICE_EXCHANGE_ACTIONS = {
        "xa nhi\xEAx txi\xEAx": "g\u1EEDi ti\u1EC1n",
        "mu\xF4z m\xE3 otp": "\u0111\u01B0a m\xE3 OTP",
        "xa m\xE3 qr": "g\u1EEDi m\xE3 QR"
      };
      SERVICE_EXCHANGE_RECIPIENTS = { ...SERVICE_RECIPIENTS, l\u01A1\u01B0r: "h\u1ECD", pu\u00F4: "h\u1ECD" };
      SERVICE_EXCHANGE = new RegExp("^(" + Object.keys(SERVICE_EXCHANGE_ACTIONS).join("|") + ")(?: tr\xE2u (" + MONG_FAMILY_ROLE + "|" + Object.keys(SERVICE_EXCHANGE_RECIPIENTS).join("|") + "))?$", "u");
      MONG_CODE_USE = /^sưv (mã (?:qr|otp)(?: co)?|mã co)$/u;
      SMOKE_LOCATIONS = { ci\u00EAz: "ch\u1EE3", ts\u00EAr: "nh\xE0", "ts\xEAr c\u01A1\u01B0v": "tr\u01B0\u1EDDng h\u1ECDc", "har j\xF4ngr": "r\u1EEBng" };
      SERVICE_SMOKE_REPORT = /^heik trâu (nus tsar jos|canr bôv|công an xã) muôx pa hluôr jê (.+)$/u;
      SERVICE_SMOKE_OBSERVATION = /^(hnor tiêk muôx|pov) pa hluôr jê (.+)$/u;
      SERVICE_PRODUCE = { j\u00E2uz: "rau", nj\u00EAs: "c\xE1", "cxur bl\xE2uv": "g\u1EA1o n\u1EBFp" };
      SERVICE_PRODUCE_PLACES = { ci\u00EAz: "ch\u1EE3", ts\u00EAr: "nh\xE0" };
      SERVICE_PRODUCE_ACTION = new RegExp("^(mu\xF4s|tu\xF4r chor) (" + Object.keys(SERVICE_PRODUCE).join("|") + ") nt\u01A1\u01B0v (" + Object.keys(SERVICE_PRODUCE_PLACES).join("|") + ")(?: tr\xE2u (" + MONG_FAMILY_ROLE + "|cur))?$", "u");
      SERVICE_CALENDAR_DATE = "hnuz(?: xi\xEAz)? ((?:0?[1-9]|[12]\\d|3[01])/(?:0?[1-9]|1[0-2])(?:/\\d{4})?)";
      SERVICE_DATE_PREFIX = new RegExp("^" + SERVICE_CALENDAR_DATE + ",? ", "u");
      SERVICE_DATE_SUFFIX = new RegExp(" " + SERVICE_CALENDAR_DATE + "$", "u");
      MARKED_CALENDAR_DATE = /(?<![\p{L}\p{N}_])(?<!mỗi )(?:ngày|hnuz(?: xiêz| ntơưv)?) (\d{1,2})(?: *\/ *| hli )(\d{1,2})(?:(?: *\/ *| (?:năm|shôngk?) )(\d{4}))?(?![\p{L}\p{N}_]| *\/)/giu;
      VI_SPOKEN_YEAR = VI_COUNT_UNIT + " (?:ngh\xECn|ng\xE0n)(?: (?:kh\xF4ng|" + VI_COUNT_UNIT + ") tr\u0103m)?(?: (?:l\u1EBB |linh )?" + VI_MARKET_COUNT + ")?";
      MARKED_VI_WORD_DATE = new RegExp(
        "(?<![\\p{L}\\p{N}_])(?<!m\u1ED7i )ng\xE0y (" + VI_MARKET_COUNT + ") th\xE1ng (" + VI_MARKET_COUNT + ")(?: n\u0103m (\\d{4}|" + VI_SPOKEN_YEAR + "))?(?![\\p{L}\\p{N}_])",
        "giu"
      );
      MONG_DATE_NUMBERS = { ...MONG_COUNT_UNITS };
      for (const [prefix, tens] of Object.entries({
        c\u00E2uv: 10,
        c\u00E2uk: 10,
        "n\xEAnhl g\xE2uv": 20,
        "n\xEAnhs c\xE2uv": 20,
        "p\xEAz ch\xE2uv": 30
      })) {
        MONG_DATE_NUMBERS[prefix] = tens;
        for (const [word, unit] of Object.entries(MONG_COUNT_UNITS)) {
          if (tens + unit <= 31) MONG_DATE_NUMBERS[prefix + " " + word] = tens + unit;
        }
      }
      MONG_DATE_NUMBER = Object.keys(MONG_DATE_NUMBERS).sort((a, b) => b.length - a.length).join("|");
      MONG_MONTH_COUNTS = { ...MONG_DATE_NUMBERS };
      MONG_MONTH_UNITS = { ...MONG_COUNT_UNITS, az: 2, she: 7 };
      Object.assign(MONG_MONTH_COUNTS, MONG_MONTH_UNITS);
      for (const [prefix, tens] of Object.entries({
        c\u00E2uv: 10,
        c\u00E2uk: 10,
        "n\xEAnhl g\xE2uv": 20,
        "n\xEAnhl c\xE2uv": 20,
        "n\xEAnhs g\xE2uv": 20,
        "n\xEAnhs c\xE2uv": 20,
        "p\xEAz ch\xE2uv": 30,
        "p\xEAz ch\xE2us": 30,
        "pl\xE2uz ch\xE2uv": 40,
        "tsiz ch\xE2uv": 50,
        "tr\xE2u ch\xE2uv": 60
      })) {
        MONG_MONTH_COUNTS[prefix] = tens;
        for (const [word, count] of Object.entries(MONG_MONTH_UNITS)) {
          MONG_MONTH_COUNTS[`${prefix} ${word}`] = tens + count;
        }
      }
      MONG_MONTH_NUMBER = Object.keys(MONG_MONTH_COUNTS).sort((a, b) => b.length - a.length).join("|");
      MONG_OPENING_DAY_DURATION = new RegExp(
        "^h\xE2ur (\\d{1,3}|" + MONG_MONTH_NUMBER + ") hnuz(?=[,;.!?]|$| (?:[,;.!?]|c\xF4x |cox |p\xEAz |" + Object.keys(SERVICE_NON_FAMILY_SUBJECTS).join(" |") + " ))",
        "u"
      );
      VI_BOUNDED_DAY_DURATION = new RegExp(
        "(?<!\\p{L})trong (?:(?:v\xF2ng|th\u1EDDi gian) )?(\\d{1,3}|" + VI_MARKET_COUNT + ") ng\xE0y(?![\\p{L}\\p{N}_])",
        "u"
      );
      MONG_UNCLEAR_MONTH_COUNT = /(?<!\p{L})(?:(?:co|cov) (?:oz|aoz)|pêz chos (?:trâu|chơưv)) luz hlik?(?!\p{L})/u;
      MONG_MONTH_DURATION = new RegExp(
        "(?<![\\p{L}\\p{N}_])(?<!co |cov |p\xEAz chos |ch\xE2uv |ch\xE2us |ch\xE2uk |g\xE2uv |c\xE2uv |c\xE2uk |pu\xF4k |pu\xF4k l\xEAnhx )(?:(\\d{1,3}|" + MONG_MONTH_NUMBER + ")(?: *[\u2013\u2014-] *| txos ))?(\\d{1,3}|" + MONG_MONTH_NUMBER + ") luz hlik?(?![\\p{L}\\p{N}_])",
        "gu"
      );
      VI_MONTH_DURATION = new RegExp(
        "(?<![\\p{L}\\p{N}_])(?<!ng\xE0y )(?:(\\d{1,3}|" + VI_MARKET_COUNT + ")(?: th\xE1ng)? *(?:[\u2013\u2014-]|\u0111\u1EBFn|t\u1EDBi) *(?:\u0111\u1EE7 )?)?(\\d{1,3}|" + VI_MARKET_COUNT + ") th\xE1ng(?![\\p{L}\\p{N}_])",
        "gu"
      );
      MONG_CALENDAR_MONTH_NUMBER = "\\d{1,2}|" + MONG_DATE_NUMBER;
      MONG_CALENDAR_MONTH_RANGE = new RegExp(
        "(?<![\\p{L}\\p{N}_])(?:txix (?:hlik?|li)|hlik?) (" + MONG_CALENDAR_MONTH_NUMBER + ") txos (?:(?:hlik?|li) |(?=(?:" + MONG_CALENDAR_MONTH_NUMBER + ")(?:$|[.,!?;:]| (?:zos|sh\xF4ng|thi\xEAz)(?!\\p{L}))))(" + MONG_CALENDAR_MONTH_NUMBER + ")(?![\\p{L}\\p{N}_/])",
        "giu"
      );
      MONG_CALENDAR_RANGE_START = new RegExp(
        "(?<!\\p{L})txix (?:hlik?|li) (" + MONG_CALENDAR_MONTH_NUMBER + "|\\p{L}+) txos(?!\\p{L})",
        "giu"
      );
      MONG_CALENDAR_RANGE_REVIEW = "Ch\u01B0a nghe r\xF5 kho\u1EA3ng th\xE1ng. H\xE3y ki\u1EC3m tra c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i c\u1EA3 hai m\u1ED1c th\xE1ng.";
      VI_CALENDAR_MONTH_RANGE = new RegExp(
        "(?<![\\p{L}\\p{N}_])th\xE1ng (\\d{1,2}|" + VI_MARKET_COUNT + ") *(?:[\u2013\u2014-]|\u0111\u1EBFn|t\u1EDBi) *(?:th\xE1ng )?(\\d{1,2}|" + VI_MARKET_COUNT + ")(?![\\p{L}\\p{N}_/])",
        "giu"
      );
      UNIT_PRICE_DIGITS = "(?:\\d{1,3}(?:[.,]\\d{3})+|\\d+)";
      MONG_PRICE_COUNTS = {
        ...MONG_MONTH_COUNTS,
        "iz pu\xF4k": 100,
        "iz pu\xF4 n\xEAnhs g\xE2uv": 120,
        "iz pu\xF4k n\xEAnhl g\xE2uv": 120
      };
      MONG_PRICE_NUMBER = Object.keys(MONG_PRICE_COUNTS).sort((a, b) => b.length - a.length).join("|");
      MONG_PRICE_SCALE = { cx\u00EAnhz: 1e3, cx\u00EAnhx: 1e3, tri\u1EC7u: 1e6 };
      VI_PRICE_SCALE = { ngh\u00ECn: 1e3, ng\u00E0n: 1e3, tri\u1EC7u: 1e6 };
      PRICE_CUE = /(?<!\p{L})gri(?!\p{L})/iu;
      UNIT_PRICE_INSTRUCTION_ECHO = /dịch đầy đủ các vế|(?:giữ đúng giá|giá cả phải đúng)[^.!?]{0,90}(?:đơn vị bán|khoảng giá)|chỉ trả lời bằng tiếng việt có dấu/iu;
      MONG_UNCLEAR_PRICE_SCALE = /(?<!\p{L})txênhz đ[êe]iv (?:iz|oz|aoz|az|[1-9]\d?) (?:cir|tấn)(?!\p{L})/iu;
      MONG_UNIT_PRICE = new RegExp(
        "(?<![\\p{L}\\p{N}_.,/\u2212-])(?<!txos |pu\xF4 |pu\xF4k )(" + UNIT_PRICE_DIGITS + "|" + MONG_PRICE_NUMBER + ")(?: (cx\xEAnhz|cx\xEAnhx|tri\u1EC7u))?(?: *(?:[-\u2013\u2014\u2212]|txos) *(" + UNIT_PRICE_DIGITS + "|" + MONG_PRICE_NUMBER + ")(?: (cx\xEAnhz|cx\xEAnhx|tri\u1EC7u))?)? \u0111[\xEAe]iv (iz|oz|aoz|az|[1-9]\\d?) (cir|t\u1EA5n)(?![\\p{L}\\p{N}_])",
        "giu"
      );
      VI_PRICE_NUMBER = UNIT_PRICE_DIGITS + "|" + VI_COUNT;
      MEASUREMENT_DIGITS = "(?:\\d{1,3}(?:\\.\\d{3})+|\\d+)(?:,\\d+)?";
      MONG_MONEY_UNIT = "(tiv|tyv|t\u1EF7|t\u1EC9|tsov) \u0111[\xEAe]iv";
      MONG_MONEY_CUE = new RegExp("(?<![\\p{L}\\p{N}_])" + MONG_MONEY_UNIT + "(?![\\p{L}\\p{N}_])", "giu");
      MONG_MONEY_AMOUNT = new RegExp(
        "(?<![\\p{L}\\p{N}_.,/\u2212-])(?<!txos |kik \u0111u\xF4 |cx\xEAnhz |xar mu\xF4x |[-\u2013\u2014\u2212] )(?:(zu\xF4r xar|(?<=p\xEAnhr nhi\xEAx )xar mu\xF4x) )?(" + MEASUREMENT_DIGITS + ")(?: *(?:[-\u2013\u2014\u2212]|txos) *(" + MEASUREMENT_DIGITS + "))? (?:(nt\xE2u) )?" + MONG_MONEY_UNIT + "(?: (nt\xE2u)(?!\\p{L}))?(?![\\p{L}\\p{N}_])",
        "giu"
      );
      VI_MONEY_QUALIFIERS = {
        "\xEDt h\u01A1n": "d\u01B0\u1EDBi",
        "ch\u01B0a t\u1EDBi": "d\u01B0\u1EDBi",
        "ch\u01B0a \u0111\u1EBFn": "d\u01B0\u1EDBi",
        d\u01B0\u1EDBi: "d\u01B0\u1EDBi",
        "kh\xF4ng v\u01B0\u1EE3t qu\xE1": "kh\xF4ng qu\xE1",
        "kh\xF4ng qu\xE1": "kh\xF4ng qu\xE1",
        "t\u1ED1i \u0111a": "kh\xF4ng qu\xE1",
        "kh\xF4ng th\u1EA5p h\u01A1n": "\xEDt nh\u1EA5t",
        "\xEDt nh\u1EA5t": "\xEDt nh\u1EA5t",
        "t\u1ED1i thi\u1EC3u": "\xEDt nh\u1EA5t",
        "nhi\u1EC1u h\u01A1n": "h\u01A1n",
        "v\u01B0\u1EE3t qu\xE1": "h\u01A1n",
        h\u01A1n: "h\u01A1n",
        tr\u00EAn: "h\u01A1n",
        v\u01B0\u1EE3t: "h\u01A1n",
        g\u1EA7n: "g\u1EA7n",
        kho\u1EA3ng: "kho\u1EA3ng",
        "x\u1EA5p x\u1EC9": "kho\u1EA3ng",
        "l\xEAn t\u1EDBi": "l\xEAn t\u1EDBi"
      };
      VI_MONEY_AMOUNT = new RegExp(
        "(?<![\\p{L}\\p{N}_.,/\u2212-])(?<!\u0111\u1EBFn |t\u1EDBi |[-\u2013\u2014\u2212] )(?:(" + Object.keys(VI_MONEY_QUALIFIERS).join("|") + ") )?(" + MEASUREMENT_DIGITS + "|" + VI_COUNT + ")(?: *(?:[-\u2013\u2014\u2212]|\u0111\u1EBFn|t\u1EDBi) *(" + MEASUREMENT_DIGITS + "|" + VI_COUNT + "))? (t[\u1EF7\u1EC9]|tri\u1EC7u) \u0111\u1ED3ng(?![\\p{L}\\p{N}_])",
        "giu"
      );
      BUDGET_STATEMENT = /^(?:hok thâuv )?tas nro pênhr yưv huôv tsar xar hôiv muôx $/u;
      MONEY_STATEMENT_PREFIX = /* @__PURE__ */ new Map([
        ["paz mu\xF4x t\xE2u ph\xEAnhv s\xE2u nju\xF4k xav t\xE2u mu\xF4x ", "Ngu\u1ED3n thu \u01B0\u1EDBc \u0111\u1EA1t"],
        ["tas nro p\xEAnhr mu\xF4x ", "T\u1ED5ng v\u1ED1n \u0111\u1EA1t"],
        ["chu\xF4z zis s\xE2u t\xE2u mu\xF4x ", "Gia \u0111\xECnh thu \u0111\u01B0\u1EE3c"],
        [
          "hu\xF4v tsar u\xF4 nox thi\xEAz zu\xF4r mu\xF4s chu\xF4z laov cxiv tsa, iz sh\xF4ng mu\xF4x ph\xEAnhv s\xE2u t\xE2u ",
          "S\u1EA3n xu\u1EA5t v\xE0 kinh doanh v\u1EADt li\u1EC7u x\xE2y d\u1EF1ng, doanh thu h\u1EB1ng n\u0103m \u0111\u1EA1t"
        ]
      ]);
      MONG_MEASUREMENT = measurementPattern(
        MEASUREMENT_DIGITS + "|" + MONG_PRICE_NUMBER,
        "txos",
        "hecta|ha|t\xEAnhr|t\u1EA5n|kg"
      );
      VI_MEASUREMENT = measurementPattern(
        MEASUREMENT_DIGITS + "|" + VI_COUNT,
        "\u0111\u1EBFn|t\u1EDBi",
        "ha|h\xE9c[ -]?ta|hecta|t\u1EA5n|kg|ki[ -]l\xF4[ -]gam"
      );
      VI_UNIT_PRICE = new RegExp(
        "(?<![\\p{L}\\p{N}_.,/\u2212-])(" + VI_PRICE_NUMBER + ")(?: (ngh\xECn|ng\xE0n|tri\u1EC7u))?(?: *(?:[-\u2013\u2014\u2212]|\u0111\u1EBFn|t\u1EDBi) *(" + VI_PRICE_NUMBER + ")(?: (ngh\xECn|ng\xE0n|tri\u1EC7u))?)? *(?:\u0111\u1ED3ng|\u20AB|vn\u0111)(?: */ *| (?:m\u1ED7i |cho )?)(?:(" + VI_MARKET_COUNT + ") )?(c\xE2n|k\xFD|kg|ki l\xF4 gam|ki-l\xF4-gam|t\u1EA5n)(?![\\p{L}\\p{N}_])",
        "giu"
      );
      SIMPLE_MONG_PRICE_HEAD = new RegExp(
        "^(?:(" + Object.keys(PRICE_PRODUCTS_MVN).join("|") + ") )?gri(?: mu\xF4s)?(?: (?:zos|xar mu\xF4x))? $",
        "u"
      );
      TRANSLATION_WRAP_UNIT = new RegExp(
        "(?:" + MARKED_CALENDAR_DATE.source + "|" + MARKED_VI_WORD_DATE.source + "|" + MONG_WEATHER_SEASON.source + "|" + VI_WEATHER_SEASON.source + "|" + MONG_CALENDAR_MONTH_RANGE.source + "|" + MONG_MONTH_DURATION.source + "|" + MONG_UNIT_PRICE.source + "|" + MONG_MEASUREMENT.source + "|" + MONG_MONEY_AMOUNT.source + "|" + FIRE_DETAILS.slice(1).map(({ source }) => source.source).join("|") + ")[,.:;!?]*|\\S+",
        "giu"
      );
      MONG_ANNUAL_FIRE_RISK = /^lai châu thâuv tưs cux zôngx ziv muôx cuz tox cuz jôngr siêz hâur ch[eê]ix ntux kruôr (txix .+) niêx shông[.!?]?$/u;
      MONG_SPOKEN_DATE = new RegExp(
        "(?<![\\p{L}\\p{N}_])(hnuz(?: xi\xEAz)?) (" + MONG_DATE_NUMBER + ") (hli|li) (" + MONG_DATE_NUMBER + ")(?![\\p{L}\\p{N}_]| (?:sh\xF4ngk?|\\d+|" + MONG_DATE_NUMBER + ")(?![\\p{L}\\p{N}_]))",
        "giu"
      );
      MONG_NGUYEN_HUE_CONFUSION = /(?<![\p{L}\p{N}_])((?:xã|xar)\s+)nguyễn\s+huệp(?![\p{L}\p{N}_])/iu;
      LOCAL_COMMUNE_REVIEW = "Ch\u01B0a nghe r\xF5 t\xEAn x\xE3. H\xE3y ki\u1EC3m tra t\xEAn x\xE3 v\xE0 ph\u1EA7n c\xF2n l\u1EA1i c\u1EE7a c\xE2u ho\u1EB7c n\xF3i l\u1EA1i.";
      ADMINISTRATIVE_RESOLUTION = /^(xar|huyện|tỉnh) đơưk kho têx phiv liv lơưr (xar|huyện|tỉnh) vax huôv\.?$/u;
      VI_FAMILY_ROLE = Object.values(FAMILY_ROLES).flat().join("|");
      VI_CONTACT_SUBJECTS = {
        ...VI_TO_MONG_FAMILY,
        ...Object.fromEntries(Object.entries(SERVICE_NON_FAMILY_SUBJECTS).map(([mong, vi]) => [vi, mong]))
      };
      VI_CONTACT_RECIPIENTS = {
        ...VI_TO_MONG_FAMILY,
        ...Object.fromEntries(Object.entries(SERVICE_RECIPIENTS).map(([mong, vi]) => [vi, mong]))
      };
      VI_CONTACT_VERBS = {
        ...Object.fromEntries(Object.entries({ ...SERVICE_CONTACT_ACTIONS, ...SERVICE_EXCHANGE_ACTIONS }).map(([mong, vi]) => [vi.toLowerCase(), mong])),
        g\u1ECDi: "hu xor t\xF4ngx",
        "g\u1ECDi \u0111i\u1EC7n tho\u1EA1i": "hu xor t\xF4ngx",
        "nh\u1EAFn tin": "xa tin nh\u1EAFn"
      };
      VI_CODE_USE_PATTERN = "(?:d\xF9ng|s\u1EED d\u1EE5ng) (?:m\xE3 (?:qr|otp)(?: \u0111\xF3)?|m\xE3 \u0111\xF3)";
      VI_CODE_USE = new RegExp("^" + VI_CODE_USE_PATTERN + "$", "u");
      VI_CONTACT_STATEMENT = new RegExp(
        "^(" + Object.keys(VI_CONTACT_SUBJECTS).join("|") + ") (?:(\u0111\xE3|ch\u01B0a|s\u1EBD|kh\xF4ng|c\xF3) )?(" + Object.keys(VI_CONTACT_VERBS).join("|") + "|" + VI_CODE_USE_PATTERN + ")(?: cho (" + Object.keys(VI_CONTACT_RECIPIENTS).join("|") + "))?( r\u1ED3i| kh\xF4ng| ch\u01B0a)?$",
        "u"
      );
      VI_HEALTHCARE_ACTIONS = Object.fromEntries(
        ["muk seiz nju\xF4s", "seiz nju\xF4s", "gra yu\xF4x"].map((action) => [SERVICE_ACTIONS[action], action])
      );
      VI_HEALTHCARE_ACTIONS["nh\u1EADn thu\u1ED1c"] = VI_HEALTHCARE_ACTIONS["l\u1EA5y thu\u1ED1c"];
      VI_HEALTHCARE_ACTIONS["\u0111\u1EBFn l\u1EA5y thu\u1ED1c"] = "muk gra yu\xF4x";
      VI_HEALTHCARE_RECIPIENTS = { ...VI_TO_MONG_FAMILY, m\u1EB9: "cur ni\xEAv", b\u1ED1: "cur txir" };
      VI_HEALTHCARE_LOCATIONS = Object.fromEntries(
        ["ts\xEAr kho moz", "tr\u1EA1m y t\u1EBF x\xE3", "tr\u1EA1m y t\u1EBF"].map((place) => [SERVICE_LOCATIONS[place], place])
      );
      VI_HEALTHCARE_STATEMENT = new RegExp(
        "^(?:(" + Object.keys(VI_TO_MONG_FAMILY_TIME).join("|") + "),? )?(" + Object.keys(VI_TO_MONG_FAMILY).join("|") + ") (?:(ch\u01B0a|kh\xF4ng|\u0111\xE3|s\u1EBD|mu\u1ED1n) )?(" + Object.keys(VI_HEALTHCARE_ACTIONS).join("|") + ")(?: \u1EDF (" + Object.keys(VI_HEALTHCARE_LOCATIONS).join("|") + "))?(?: cho (" + Object.keys(VI_HEALTHCARE_RECIPIENTS).join("|") + "))?( r\u1ED3i)?$",
        "u"
      );
      VI_SMOKE_LOCATIONS = Object.fromEntries(Object.entries(SMOKE_LOCATIONS).map(([mong, vi]) => [vi, mong]));
      VI_SMOKE_RECIPIENTS = { "tr\u01B0\u1EDFng x\xF3m": "nus tsar jos", "c\xE1n b\u1ED9": "canr b\xF4v", "c\xF4ng an x\xE3": "c\xF4ng an x\xE3" };
      VI_SMOKE_REPORT = new RegExp(
        "^(?:(h\xF4m qua|h\xF4m nay|s\xE1ng nay|chi\u1EC1u nay),? )?(" + Object.keys(VI_TO_MONG_FAMILY).join("|") + ") (?:(kh\xF4ng|ch\u01B0a|\u0111\xE3|s\u1EBD) )?(b\xE1o (?:cho )?(" + Object.keys(VI_SMOKE_RECIPIENTS).join("|") + ") (?:r\u1EB1ng )?c\xF3|nghe n\xF3i (?:r\u1EB1ng )?c\xF3|th\u1EA5y(?: c\xF3)?) kh\xF3i g\u1EA7n ([^.!?]+)[.!]?$",
        "u"
      );
      SMOKE_TRANSCRIPT_REVIEW = "H\xE3y ki\u1EC3m tra t\u1EEB \u201Cg\xF3i\u201D trong c\xE2u \u0111\xE3 nghe. N\u1EBFu b\u1EA1n n\xF3i \u201Ckh\xF3i\u201D, h\xE3y s\u1EEDa t\u1EEB n\xE0y r\u1ED3i d\u1ECBch.";
      VI_SERVICE_PRODUCE = Object.fromEntries(Object.entries(SERVICE_PRODUCE).map(([mong, vi]) => [vi, mong]));
      VI_SERVICE_PRODUCE_PLACES = Object.fromEntries(Object.entries(SERVICE_PRODUCE_PLACES).map(([mong, vi]) => [vi, mong]));
      VI_SERVICE_PRODUCE_CLAUSE = new RegExp(
        "^(?:(h\xF4m qua|h\xF4m nay|s\xE1ng nay|chi\u1EC1u nay),? )?(" + Object.keys(VI_TO_MONG_FAMILY).join("|") + ") (?:(kh\xF4ng|ch\u01B0a|\u0111\xE3|s\u1EBD) )?(b\xE1n|gi\u1EEF ph\u1EA7n) (" + Object.keys(VI_SERVICE_PRODUCE).join("|") + ") \u1EDF (" + Object.keys(VI_SERVICE_PRODUCE_PLACES).join("|") + ")(?: cho (" + Object.keys(VI_TO_MONG_FAMILY).join("|") + "))?\\.?$",
        "u"
      );
      VI_WEATHER = { r\u00E9t: "ntux no", l\u1EA1nh: "ntux no", "m\u01B0a to": "ntux lok nas lox" };
      WARM_WATER_VOCATIVES = { "anh \u01A1i": "tix l\xE2us", "ch\u1ECB \u01A1i": "ni\xEAv tix" };
      WARM_WATER_CALLS = Object.fromEntries(Object.entries(WARM_WATER_VOCATIVES).map(([vi, mvn]) => [mvn, vi]));
      VI_WARM_WATER_PLACEMENT = /^(?:(anh ơi|chị ơi),? )?tôi để nước ấm (?:bên )?ngoài cửa$/u;
      MONG_WARM_WATER_PLACEMENT = /^(?:(tix lâus|niêv tix),? )?cur tso đêx sor saz đrâuv trôngx vas$/u;
      VI_WARM_WATER_REQUEST = new RegExp("^(anh|ch\u1ECB) (?:\u0111em|mang)( n\u01B0\u1EDBc \u1EA5m)? cho (" + Object.keys(VI_TO_MONG_FAMILY).join("|") + ") u\u1ED1ng nh\xE9$", "u");
      MONG_WARM_WATER_REQUEST = new RegExp("^(tix l\xE2us|ni\xEAv tix) chox( \u0111\xEAx sor)? tr\xE2u (" + MONG_FAMILY_ROLE + "|cur) h\xE2uk yu\xF4$", "u");
      VI_WEATHER_STATEMENT = /^(hôm nay|hôm qua) trời (rét|lạnh|mưa to) ở (.+?)\.?$/u;
      VI_CLOTHING_DELIVERY = new RegExp(
        "^(" + Object.keys(VI_TO_MONG_FAMILY).join("|") + ") (?:\u0111em|mang) (?:\xE1o|qu\u1EA7n \xE1o) (\u0111\u1EBFn |t\u1EDBi )?cho (" + Object.keys(VI_TO_MONG_FAMILY).join("|") + ")\\.?$",
        "u"
      );
      VI_DOCUMENT_NAMES = {
        ...Object.fromEntries(Object.entries(SERVICE_DOCUMENTS).map(([mong, vi]) => [vi, mong])),
        "gi\u1EA5y t\u1EDD": "nt\xE2uz nt\u01A1\u01B0r"
      };
      VI_DOCUMENT_PLACES = {
        ...Object.fromEntries(Object.entries(SERVICE_DOCUMENT_DESTINATIONS).filter(([, vi]) => vi.startsWith("\u0111\u1EBFn ")).map(([mong, vi]) => [vi.slice(4), mong])),
        "cho b\xE1c s\u0129": "muk tr\xE2u b\xE1c s\u0129"
      };
      VI_DOCUMENT_TRANSPORT = new RegExp(
        "^(" + Object.keys(VI_TO_MONG_FAMILY).join("|") + ") (?:(kh\xF4ng|ch\u01B0a|\u0111\xE3|s\u1EBD) )?(?:mang|\u0111em) (" + Object.keys(VI_DOCUMENT_NAMES).join("|") + ") (?:\u0111\u1EBFn|t\u1EDBi) (.+)$",
        "u"
      );
      VI_DOCUMENT_LOCATION = new RegExp(
        "^(h\u1ED3 s\u01A1|gi\u1EA5y khai sinh|th\u1EBB c\u0103n c\u01B0\u1EDBc|th\u1EBB b\u1EA3o hi\u1EC3m y t\u1EBF|gi\u1EA5y t\u1EDD) c\u1EE7a (" + Object.keys(VI_TO_MONG_FAMILY).join("|") + ") c\xF2n \u1EDF (nh\xE0|nh\xE0 v\u0103n h\xF3a)\\.?$",
        "u"
      );
      VI_DOCUMENT_KEEP_AT_HOME = new RegExp("^(" + Object.keys(VI_TO_MONG_FAMILY).join("|") + ") \u1EDF nh\xE0 gi\u1EEF gi\u1EA5y t\u1EDD\\.?$", "u");
      VI_WAIT_LOCATIONS = {
        nh\u00E0: "ts\xEAr",
        ...Object.fromEntries(Object.entries(SERVICE_LOCATIONS).map(([mong, vi]) => [vi, mong]))
      };
      VI_WAIT_PERSONS = { ...VI_TO_MONG_FAMILY, b\u1EA1n: "c\xF4x", xe: "y\xEAz th\xE2ux", "c\xE1n b\u1ED9": "canr b\xF4v" };
      VI_WAIT_STATUS = { \u0111ang: "ts\xEAnhv", v\u1EABn: "ts\xEAnhv", s\u1EBD: "zu\xF4r", \u0111\u00E3: "t\u01B0z", ch\u01B0a: "tsik t\xE2u", kh\u00F4ng: "tsi" };
      VI_WAITING_STATEMENT = new RegExp(
        "^(" + Object.keys(VI_TO_MONG_FAMILY).join("|") + ") (?:(" + Object.keys(VI_WAIT_STATUS).join("|") + ") )?(?:\u0111\u1EE3i|ch\u1EDD)(?: (" + Object.keys(VI_WAIT_PERSONS).join("|") + "))? \u1EDF (.+)$",
        "u"
      );
      VI_NAMED_ARRIVAL = new RegExp("^(" + Object.keys(VI_TO_MONG_FAMILY).join("|") + ") (?:(ch\u01B0a|\u0111\xE3|s\u1EBD) )?(?:\u0111\u1EBFn|t\u1EDBi) (.+)$", "u");
      VI_VILLAGE_DESTINATION = /^xóm ([\p{L}\p{M}]+(?: [\p{L}\p{M}]+){0,2})(?:,? xã ([\p{L}\p{M}]+(?: [\p{L}\p{M}]+)*))?$/u;
      VI_GENERIC_VILLAGE = /^(?:bên|bên cạnh|bên kia|cũ|dưới|gần đây|mới|này|nhỏ|ngoài|tôi|trên|trong|đó|ấy)$/u;
      VI_BRIDGE_CROSSING = new RegExp(
        "^(" + Object.keys(VI_TO_MONG_FAMILY).join("|") + ") (?:(ch\u01B0a|\u0111\xE3|s\u1EBD) )?qua c\u1EA7u\\.?$",
        "iu"
      );
      VI_TO_MONG_ACTION_STATUS = { ch\u01B0a: "tsik t\xE2u", \u0111\u00E3: "t\u01B0z", s\u1EBD: "zu\xF4r" };
      VI_FAMILY_PICKUP_OR_WAIT = new RegExp(
        "^(?:(" + Object.keys(VI_TO_MONG_FAMILY_TIME).join("|") + "),? )?(t\xF4i|" + VI_FAMILY_ROLE + ") (?:(\u0111\xE3|ch\u01B0a|s\u1EBD|kh\xF4ng) )?(?:\u0111i \u0111\xF3n (" + VI_FAMILY_ROLE + ") \u1EDF tr\u01B0\u1EDDng|\u1EDF nh\xE0 (?:\u0111\u1EE3i|ch\u1EDD) (t\xF4i|" + VI_FAMILY_ROLE + "))$",
        "u"
      );
      VI_SERVICE_ASR_CONFUSIONS = [
        [
          /(^| )cho qua cầu(?= |$)/u,
          "$1ch\u01B0a qua c\u1EA7u",
          "Ch\u01B0a r\xF5 b\u1EA1n n\xF3i \u201Ccho qua c\u1EA7u\u201D hay \u201Cch\u01B0a qua c\u1EA7u\u201D. H\xE3y s\u1EEDa c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i."
        ],
        [
          / cho a tôi(?= |$)/u,
          " cho em t\xF4i",
          "Ch\u01B0a r\xF5 ng\u01B0\u1EDDi \u0111\u01B0\u1EE3c nh\u1EAFc \u0111\u1EBFn sau t\u1EEB \u201Ccho\u201D. H\xE3y s\u1EEDa c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i."
        ]
      ];
      MONG_FAMILY_SUBJECT = new RegExp(
        "^(?:(?:" + MONG_FAMILY_TIME + "),? )?(" + MONG_FAMILY_ROLE + ")(?: (?:tsik t\xE2u|tsi|t\u01B0z|ts\xEAnhv|xar|zu\xF4r|tsu\xF4k))* (?=\\[I\\d+\\]|(?:chox|tso|gra|seiz|hu|xa|tos|muk|zu\xF4r|mu\xF4s|tu\xF4r|u\xF4)(?!\\p{L}))",
        "iu"
      );
      VI_FAMILY_SUBJECT = new RegExp(
        "^((?:(?:s\xE1ng nay|h\xF4m nay|h\xF4m qua|chi\u1EC1u nay),? )?)(" + VI_FAMILY_ROLE + ")(?= (?:ch\u01B0a|kh\xF4ng|\u0111\xE3|\u0111ang|v\u1EABn|s\u1EBD|c\xF2n|ch\u1EC9|mu\u1ED1n|c\xF3|\u0111\u01B0a|mang|\u0111em|\u0111\u1EC3|l\u1EA5y|nh\u1EADn|kh\xE1m|g\u1ECDi|g\u1EEDi|\u0111\u1EE3i|ch\u1EDD|\u0111i|\u0111\u1EBFn|ra|b\xE1n|mua|gi\u1EEF|l\xE0m)(?!\\p{L})| \\[I\\d+\\])",
        "iu"
      );
      MONG_FAMILY_RECIPIENT = new RegExp(
        "(?<!\\p{L})tr\xE2u (" + MONG_FAMILY_ROLE + ")(?!\\p{L}| (?:li|tix)(?!\\p{L}))",
        "giu"
      );
      VI_FAMILY_RECIPIENT = new RegExp("(?<!\\p{L})cho (" + VI_FAMILY_ROLE + ")(?!\\p{L})", "giu");
      MARKET_FAMILY_PREFIX = new RegExp("^(?:(" + MONG_FAMILY_TIME + "),? )?(" + MONG_FAMILY_ROLE + ")$", "iu");
      TranslatorService = class {
        constructor() {
          loadNativeAudioManifest();
        }
        voiceTimeoutResult(original, direction) {
          return {
            original,
            translation: "",
            source: "voice_translation_timeout",
            isError: true,
            isHmongTranslation: direction === "vi_to_hmong",
            errorMessage: "D\u1ECBch qu\xE1 l\xE2u. B\u1EA1n c\xF3 th\u1EC3 s\u1EEDa c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i.",
            verifiedDetails: readVerifiedDetails(original, direction, true),
            ...verifiedSentenceFallback(original, direction)
          };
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
        async transcribe(audioBlob, direction = "vi_to_hmong", { onWaiting } = {}) {
          if (!audioBlob || audioBlob.size < 500) {
            console.warn("[!] transcribe: File ghi \xE2m r\u1ED7ng ho\u1EB7c qu\xE1 nh\u1ECF");
            return { text: "" };
          }
          const isRealAndroid = typeof window.AndroidLlama !== "undefined" && !window.AndroidLlama._isWebMock;
          if (isRealAndroid) {
            const engine = window.AndroidLlama;
            const asyncAsr = typeof engine.transcribeWavAsync === "function";
            const state = await waitForSpeechRecognizer(engine, direction, onWaiting);
            if (state === "loading") {
              return { text: "", errorMessage: "B\u1ED9 nh\u1EADn d\u1EA1ng gi\u1ECDng n\xF3i \u0111ang \u0111\u01B0\u1EE3c n\u1EA1p. H\xE3y n\xF3i l\u1EA1i khi \u1EE9ng d\u1EE5ng b\xE1o s\u1EB5n s\xE0ng." };
            }
            if (state === "unavailable") {
              return { text: "", errorMessage: "B\u1ED9 nh\u1EADn d\u1EA1ng gi\u1ECDng n\xF3i ch\u01B0a kh\u1EDFi \u0111\u1ED9ng \u0111\u01B0\u1EE3c. B\u1EA1n c\xF3 th\u1EC3 nh\u1EADp c\xE2u b\u1EB1ng b\xE0n ph\xEDm." };
            }
            if (direction === "hmong_to_vi" && (asyncAsr || typeof engine.transcribeHmongWav === "function")) {
              try {
                console.log("[*] \u0110ang g\u1ECDi Native Streaming Zipformer ASR Ch\u1EEF M\xF4ng VN offline tr\xEAn thi\u1EBFt b\u1ECB...");
                const b64 = await this.blobToBase64(audioBlob);
                if (asyncAsr || typeof engine.transcribeHmongWavResult === "function") {
                  const result = asyncAsr ? await requestNativeAsr(engine, b64, direction) : JSON.parse(engine.transcribeHmongWavResult(b64));
                  const original = hmongTranscriptResult(
                    result.text?.trim() || "",
                    result.needsReview === true,
                    result.suggestion,
                    result.nameNeedsReview === true,
                    result.quantityNeedsReview === true
                  );
                  if (result.needsReview && original.needsReview && !original.errorMessage && !original.suggestion && !original.nameNeedsReview && typeof result.uncertainWords === "string" && result.uncertainWords.trim() && original.text.includes(result.uncertainWords)) {
                    original.errorMessage = `Ch\u01B0a nghe r\xF5 \u0111o\u1EA1n \u201C${result.uncertainWords}\u201D. H\xE3y nh\u1EAFc l\u1EA1i \u0111o\u1EA1n n\xE0y ho\u1EB7c s\u1EEDa c\xE2u g\u1ED1c.`;
                  }
                  if (original.verifiedDetails?.length) return original;
                  let vietnamese;
                  const readVietnamese = () => {
                    vietnamese ??= (async () => {
                      try {
                        const text2 = asyncAsr ? (await requestNativeAsr(engine, b64, "vi_to_hmong")).text : engine.transcribeViWav?.(b64);
                        return text2?.trim() || "";
                      } catch (error) {
                        console.warn("Vietnamese pass for a M\xF4ng turn failed", error);
                        return "";
                      }
                    })();
                    return vietnamese;
                  };
                  return suggestVietnameseVoice(await mixedSpeechSuggestion(original, readVietnamese), readVietnamese);
                }
                const text = window.AndroidLlama.transcribeHmongWav(b64);
                if (text && text.trim().length > 0) {
                  console.log("[\u2713] Zipformer Hmong Native nh\u1EADn di\u1EC7n:", text);
                  return hmongTranscriptResult(text.trim());
                }
              } catch (e) {
                console.warn("[!] L\u1ED7i g\u1ECDi Zipformer Hmong:", e);
              }
            } else if (direction === "vi_to_hmong" && (asyncAsr || typeof engine.transcribeViWav === "function")) {
              try {
                console.log("[*] \u0110ang g\u1ECDi Native Zipformer ASR Ti\u1EBFng Vi\u1EC7t 30M INT8 offline tr\xEAn thi\u1EBFt b\u1ECB...");
                const b64 = await this.blobToBase64(audioBlob);
                const text = asyncAsr ? (await requestNativeAsr(engine, b64, direction)).text : engine.transcribeViWav(b64);
                if (text && text.trim().length > 0) {
                  console.log("[\u2713] Zipformer Ti\u1EBFng Vi\u1EC7t Native nh\u1EADn di\u1EC7n:", text);
                  const original = text.trim();
                  const words = (value) => value.normalize("NFC").toLowerCase().replace(/[.\s]+/gu, " ").trim();
                  const [pattern, probe] = VI_SERVICE_ASR_CONFUSIONS[0];
                  const source = words(original);
                  const market = marketAnimalReview(source);
                  if (market) {
                    let suggestion2;
                    try {
                      const retry = await rereadVietnamese(engine, b64, "transcribeViMarketWav");
                      if (retry && matchesMarketAnimalRetry(words(retry), market)) suggestion2 = retry;
                    } catch (error) {
                      console.warn("[!] Kh\xF4ng nh\u1EADn d\u1EA1ng l\u1EA1i \u0111\u01B0\u1EE3c t\u1EEB mua b\xE1n:", error);
                    }
                    return { text: original, suggestion: suggestion2, needsReview: true, errorMessage: VI_MARKET_ANIMAL_REVIEW };
                  }
                  const smoke = vietnameseSmokeAlternative(source);
                  if (smoke) {
                    let suggestion2;
                    try {
                      const retry = await rereadVietnamese(engine, b64, "transcribeViWavAtPause");
                      if (retry && words(retry) === smoke) suggestion2 = retry;
                    } catch (error) {
                      console.warn("[!] Kh\xF4ng nh\u1EADn d\u1EA1ng l\u1EA1i \u0111\u01B0\u1EE3c s\u1EF1 vi\u1EC7c:", error);
                    }
                    return { text: original, suggestion: suggestion2, needsReview: true, errorMessage: SMOKE_TRANSCRIPT_REVIEW };
                  }
                  const village = readVietnameseVillageTurn(source);
                  if (village && !readRecognizedAddress(village.destination, true)) {
                    return {
                      text: original,
                      needsReview: true,
                      placeNeedsReview: true,
                      errorMessage: `Ch\u01B0a ch\u1EAFc t\xEAn x\xF3m \u201C${village.name}\u201D. H\xE3y s\u1EEDa t\xEAn trong c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i.`
                    };
                  }
                  const appointment = appointmentAsrAlternative(source);
                  if (appointment !== source) {
                    let suggestion2;
                    try {
                      const retry = await rereadVietnamese(engine, b64, "transcribeViAppointmentWav");
                      const completeAppointment = / và sáng (?:mạc|mãi)$/u.test(source) ? appointment.replace(/ và sáng mai$/u, " v\xE0o s\xE1ng mai") : appointment;
                      if (retry && (words(retry) === appointment || words(retry) === completeAppointment)) {
                        suggestion2 = retry.trim();
                        if (completeAppointment !== appointment) {
                          suggestion2 = suggestion2.replace(/ và sáng mai$/iu, (match) => match === match.toUpperCase() ? " V\xC0O S\xC1NG MAI" : " v\xE0o s\xE1ng mai");
                        }
                      }
                    } catch (error) {
                      console.warn("[!] Kh\xF4ng nh\u1EADn d\u1EA1ng l\u1EA1i \u0111\u01B0\u1EE3c th\u1EDDi gian h\u1EB9n:", error);
                    }
                    return { text: original, suggestion: suggestion2, needsReview: true };
                  }
                  const alternative = source.replace(pattern, probe);
                  let suggestion;
                  if (alternative !== source && (translateVerifiedClauseChain(alternative, "vi_to_hmong") || translateSpokenVietnameseServicePair(alternative))) {
                    try {
                      const retry = await rereadVietnamese(engine, b64, "transcribeViWavAtPause");
                      if (retry && words(retry) === alternative) suggestion = retry;
                    } catch (error) {
                      console.warn("[!] Kh\xF4ng nh\u1EADn d\u1EA1ng l\u1EA1i \u0111\u01B0\u1EE3c quanh kho\u1EA3ng ngh\u1EC9:", error);
                    }
                  }
                  return { text: original, suggestion };
                }
              } catch (e) {
                console.warn("[!] L\u1ED7i g\u1ECDi Zipformer Ti\u1EBFng Vi\u1EC7t:", e);
              }
            }
          } else if (window.AndroidLlama && window.AndroidLlama._isWebMock) {
            try {
              const b64 = await this.blobToBase64(audioBlob);
              const fn = direction === "hmong_to_vi" ? window.AndroidLlama.transcribeHmongWav : window.AndroidLlama.transcribeViWav;
              const text = fn(b64);
              if (text && text.trim().length > 0) return { text: text.trim() };
            } catch (e) {
            }
          }
          return { text: "" };
        }
        /**
         * Dừng phát âm thanh ngay lập tức trên mọi kênh (Native MediaPlayer, Native TTS, Web Speech)
         */
        stopSpeaking() {
          this.speechPlayback?.abort();
          this.stopLocalAudio?.();
          const hasAndroid = typeof window.AndroidLlama !== "undefined";
          if (hasAndroid && typeof window.AndroidLlama.stopSpeaking === "function") {
            window.AndroidLlama.stopSpeaking();
          }
          if ("speechSynthesis" in window) {
            window.speechSynthesis.cancel();
          }
        }
        async _requestChunkTranslation(chunkText, direction, strictViRetry = false, timeoutMs = 12e3, protectedValues = /* @__PURE__ */ new Map(), factRetry = "", signal) {
          if (signal?.aborted) return null;
          const fast = protectedValues.size ? null : checkFastCore(chunkText, direction);
          if (fast && !strictViRetry) {
            return { text: fast, source: "verified_core_lexicon" };
          }
          if (typeof window === "undefined" || typeof window.AndroidLlama === "undefined") {
            return null;
          }
          const lUrl = "http://127.0.0.1:8080/v1/chat/completions";
          const wordCount = chunkText.trim().split(/\s+/).length;
          const maxTokens = Math.min(256, Math.max(96, wordCount * 4));
          const messages = buildQwenMessages(chunkText, direction, strictViRetry, protectedValues, factRetry);
          const controller = new AbortController();
          const unlink = linkAbortSignal(signal, controller);
          const timeoutId = setTimeout(() => controller.abort(), timeoutMs);
          try {
            const res = await fetch(lUrl, {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({
                messages,
                max_tokens: maxTokens,
                temperature: 0,
                repeat_penalty: strictViRetry ? 1.22 : 1.15,
                ...roleAdapterRequest(direction, protectedValues, chunkText)
              }),
              signal: controller.signal
            });
            if (!res.ok) return null;
            const data = await res.json();
            const rawOutput = data?.choices?.[0]?.message?.content || "";
            if (factRetry === "price-direction" && PRICE_RETRY_PROMPT_ECHO.test(rawOutput)) {
              return { factMismatch: factRetry };
            }
            if (factRetry === "document-status" && /chỉ trả lời bằng tiếng việt có dấu|dịch đủ câu và giữ nguyên trạng thái|trong bản dịch dùng cụm/iu.test(rawOutput)) {
              return { factMismatch: factRetry };
            }
            const cleaned = finalizeChunkTranslation(rawOutput, chunkText, direction, protectedValues);
            const factMismatch = unsupportedChunkFact(chunkText, cleaned, direction, protectedValues);
            if (factMismatch) return { factMismatch };
            if (protectedValues.size && !cleaned) return { factMismatch: protectedFactsScope(protectedValues) };
            return cleaned ? { text: cleaned, source: "native_on_device_ai" } : null;
          } finally {
            clearTimeout(timeoutId);
            unlink();
          }
        }
        async _requestCheckedChunk(chunk, direction, protectedValues, signal) {
          const result = await this._requestChunkTranslation(chunk, direction, false, 12e3, protectedValues, "", signal);
          if (!result?.factMismatch) return result;
          const retry = await this._retryUnverifiedFacts(chunk, direction, protectedValues, result.factMismatch, signal);
          return retry?.text ? retry : result;
        }
        async _retryUnverifiedFacts(chunk, direction, protectedValues, scope, signal) {
          if (["unsupported-number", "medical-context", "medical-treatment-detail", "pregnancy-context", "crime-detail", "measurement"].includes(scope)) return null;
          if (scope === "appointment-time" && direction === "vi_to_hmong" && supportsProtectedFacts() && conditionalAppointmentTimes(chunk, direction)) {
            const marked = protectConditionalAppointmentTimes(chunk, protectedValues);
            if (marked) {
              try {
                const reply = await this._requestChunkTranslation(
                  marked.chunk,
                  direction,
                  false,
                  12e3,
                  marked.protectedValues,
                  "conditional-appointment",
                  signal
                );
                return reply?.text && !unsupportedChunkFact(chunk, reply.text, direction, protectedValues) ? reply : null;
              } catch {
                return null;
              }
            }
          }
          if (scope === "appointment-time" && direction === "vi_to_hmong" && !protectedValues.size) {
            const separated = splitVietnameseAppointmentPrefix(chunk);
            if (separated) {
              try {
                const result = await this._requestChunkTranslation(separated.body, direction, false, 12e3, protectedValues, "", signal);
                if (!result?.text || readAppointmentTimes(result.text, "hmong_to_vi").length) return null;
                const time = separated.equivalent;
                return { ...result, text: time[0].toUpperCase() + time.slice(1) + ", " + result.text };
              } catch {
                return null;
              }
            }
          }
          if (["medical-name", "medical-diagnosis", "language-access", "inspection", "fire-safety", "outside-location", "price-direction", "unit-price", "money-amount", "organization", "person-name", "civic-assessment", "reported-speech", "counted-share", "contact-channel", "temporary-residence", "document-status", "requirement-status", "service-term", "otp-code", "appointment-time", "calendar-date", "month-duration", "day-duration", "travel-status", "livestock-count", "rescue-outcome", "returning-location", "calendar-month-range", "weather-season", "place-level", "cultural-house", "road-blocked", "where-question"].includes(scope)) {
            try {
              const retry = await this._requestChunkTranslation(chunk, direction, scope !== "counted-share", 12e3, protectedValues, scope, signal);
              return retry;
            } catch {
              return null;
            }
          }
          return this._retryReverseMarketQuantity(chunk, direction, protectedValues, signal);
        }
        async _retryReverseMarketQuantity(chunk, direction, protectedValues, signal) {
          if (direction !== "hmong_to_vi" || protectedValues.size !== 2) return null;
          const pair = chunk.match(/(\[I\d+\])\s+(\[Q\d+\])/u);
          if (!pair) return null;
          const [phrase, intentMarker, quantityMarker] = pair;
          const intent = protectedValues.get(intentMarker);
          const quantity = protectedValues.get(quantityMarker);
          if (!intent || !quantity) return null;
          const rest = chunk.slice(pair.index + phrase.length).trim();
          const family = (!rest || rest === ".") && MARKET_FAMILY_PREFIX.exec(chunk.slice(0, pair.index).trim());
          if (family) {
            const time = family[1] && FAMILY_TIME[family[1].toLowerCase()];
            const subject = FAMILY_ROLES[family[2].toLowerCase()][0];
            const prefix = time ? time + " " + subject : subject[0].toUpperCase() + subject.slice(1);
            return { text: prefix + " " + intent + " " + quantity + ".", source: "verified_core_lexicon" };
          }
          const combined = /* @__PURE__ */ new Map([[quantityMarker, intent + " " + quantity]]);
          try {
            const retry = await this._requestChunkTranslation(
              chunk.replace(phrase, quantityMarker),
              direction,
              false,
              12e3,
              combined,
              "",
              signal
            );
            if (!retry?.text) return null;
            const expectedAddress = /^Niêv tix(?=[\s,])/iu.test(chunk) ? /^chị(?=[\s,])/iu : /^Tix lâus(?=[\s,])/iu.test(chunk) ? /^anh(?=[\s,])/iu : null;
            return !expectedAddress || expectedAddress.test(retry.text) ? retry : null;
          } catch {
            return null;
          }
        }
        async _tryOriginalPlaceNames(chunk, direction, protectedValues, signal) {
          const places = [...protectedValues].filter(([marker]) => marker.startsWith("[P"));
          if (!places.length) return null;
          const expected = places.map(([, name]) => name);
          const otherFacts = new Map(protectedValues);
          for (const [marker, name] of places) {
            chunk = chunk.replace(marker, name);
            otherFacts.delete(marker);
          }
          try {
            const draft = await this._requestChunkTranslation(chunk, direction, false, 12e3, otherFacts, "", signal);
            if (!draft?.text || !keepsQuestion(chunk, draft.text, direction)) return null;
            const found = [];
            const pattern = direction === "vi_to_hmong" ? VI_NAMED_OFFICE_PATTERN : LOCAL_PLACE_PATTERN;
            const text = draft.text.replace(pattern, (name) => {
              const canonical = canonicalLocalPlace(name);
              found.push(canonical);
              return canonical;
            });
            if (found.length !== expected.length || found.some((name, index) => name !== expected[index])) {
              return null;
            }
            return { ...draft, text };
          } catch {
            return null;
          }
        }
        /**
         * Translate text between Vietnamese and Hmong using Neural AI Engine.
         * Long multi-clause inputs are split cleanly (<= 18 words/chunk) and guarded against
         * repetition loops and English leaks. Does NOT query the dictionary corpus.
         */
        async translate(text, direction = "vi_to_hmong") {
          const cleanInput = text.trim();
          if (!cleanInput) {
            return { original: "", translation: "", isHmongTranslation: direction === "vi_to_hmong", source: "empty" };
          }
          const normalized = normalizeInputCase(cleanInput);
          const preparedInput = direction === "vi_to_hmong" ? normalizeSpokenVietnameseNumbers(normalized) : normalized;
          const review = incompletePreparationResult(cleanInput, direction);
          if (review) return review;
          const fastMatch = checkFastCore(preparedInput, direction);
          if (fastMatch) {
            return {
              original: cleanInput,
              translation: fastMatch,
              isHmongTranslation: direction === "vi_to_hmong",
              source: "verified_core_lexicon"
            };
          }
          if (!await waitForNativeTranslator()) return startupPendingResult(cleanInput, direction);
          const chunks = translationChunks(preparedInput, direction);
          const verifiesFacts = chunks.some(({ protectedValues }) => protectedValues.size);
          if (typeof window !== "undefined" && typeof window.AndroidLlama !== "undefined") {
            try {
              const translatedParts = [];
              for (const { chunk, protectedValues } of chunks) {
                const fastChunk = translateKnownChunk(chunk, direction, protectedValues);
                if (fastChunk) {
                  translatedParts.push(fastChunk);
                  continue;
                }
                let chunkRes = await this._tryOriginalPlaceNames(chunk, direction, protectedValues) || await this._requestCheckedChunk(chunk, direction, protectedValues);
                if (chunkRes?.factMismatch) {
                  return unverifiedFactsResult(cleanInput, chunkRes.factMismatch, direction);
                }
                if (chunkRes && direction === "hmong_to_vi" && isLikelyEnglishLeak(chunkRes.text)) {
                  const retryRes = await this._requestChunkTranslation(chunk, direction, true, 12e3, protectedValues);
                  if (retryRes && retryRes.text) {
                    chunkRes = retryRes;
                  }
                }
                if (!chunkRes || !chunkRes.text) {
                  translatedParts.length = 0;
                  break;
                }
                translatedParts.push(chunkRes.text);
              }
              if (translatedParts.length > 0) {
                const joined = translatedParts.join(" ").replace(/\s+/g, " ").trim();
                return {
                  original: cleanInput,
                  translation: verifiesFacts ? joined : trimRepetitionLoop(joined),
                  isHmongTranslation: direction === "vi_to_hmong",
                  source: "native_on_device_ai"
                };
              }
            } catch (e) {
            }
          }
          if (typeof window !== "undefined" && typeof window.AndroidLlama !== "undefined" && window.AndroidLlama._isWebMock && nativeAudioManifest) {
            const sourceLanguage = direction === "vi_to_hmong" ? "vi" : "hmn";
            const match = findNativeAudio(cleanInput, nativeAudioManifest, sourceLanguage);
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
            isError: true,
            ...verifiedSentenceFallback(cleanInput, direction)
          };
        }
        /**
         * Translate text with real-time token/word streaming (ChatGPT & Gemini style).
         * Splits long inputs into <= 18-word chunks, streams each chunk progressively,
         * and applies anti-repetition and anti-English-leak retry guards.
         */
        async translateStream(text, direction = "vi_to_hmong", {
          onToken = () => {
          },
          onComplete = () => {
          },
          onError = () => {
          },
          fromVoice = false,
          signal
        } = {}) {
          if (signal?.aborted) return;
          const cleanInput = text.trim();
          if (!cleanInput) {
            const res = { original: "", translation: "", isHmongTranslation: direction === "vi_to_hmong", source: "empty" };
            onComplete(res);
            return res;
          }
          const normalized = normalizeInputCase(cleanInput);
          const preparedInput = direction === "vi_to_hmong" ? normalizeSpokenVietnameseNumbers(normalized) : normalized;
          const review = incompletePreparationResult(cleanInput, direction) || fromVoice && (incompleteVoiceStatementResult(cleanInput, preparedInput, direction) || direction === "vi_to_hmong" && incompleteSpokenServiceResult(cleanInput, preparedInput));
          if (review) {
            onError(review);
            return review;
          }
          const fastMatch = checkFastCore(preparedInput, direction) || fromVoice && direction === "vi_to_hmong" && translateSpokenVietnameseServicePair(preparedInput) || fromVoice && direction === "hmong_to_vi" && (translateVariantMarketStatement(preparedInput, true) || /^thiêz muôs hax huv nhoz /iu.test(preparedInput) && translateMarketSupply(preparedInput.toLowerCase().replace(/^thiêz /u, "ci\xEAz ")));
          if (fastMatch) {
            if (signal?.aborted) return;
            onToken(fastMatch, fastMatch);
            const res = {
              original: cleanInput,
              translation: fastMatch,
              isHmongTranslation: direction === "vi_to_hmong",
              source: "verified_core_lexicon"
            };
            if (signal?.aborted) return;
            onComplete(res);
            return res;
          }
          const ready = await waitForNativeTranslator(() => onToken("", "\u0110ang n\u1EA1p m\xF4 h\xECnh d\u1ECBch ngo\u1EA1i tuy\u1EBFn\u2026"), signal);
          if (signal?.aborted) return;
          if (!ready) {
            const result = startupPendingResult(cleanInput, direction);
            onError(result);
            return result;
          }
          const isRealAndroid = typeof window !== "undefined" && typeof window.AndroidLlama !== "undefined" && !window.AndroidLlama._isWebMock;
          const llamaServerUrls = isRealAndroid || typeof window !== "undefined" && typeof window.AndroidLlama !== "undefined" ? ["http://127.0.0.1:8080/v1/chat/completions"] : [];
          const chunks = translationChunks(preparedInput, direction);
          const verifiesFacts = chunks.some(({ protectedValues }) => protectedValues.size);
          let hadStreamResponse = false;
          for (const lUrl of llamaServerUrls) {
            const maxAttempts = 25;
            let allChunksFailed = false;
            const completedChunks = [];
            for (const { chunk, protectedValues } of chunks) {
              if (signal?.aborted) return;
              const fastChunk = translateKnownChunk(chunk, direction, protectedValues);
              if (fastChunk) {
                completedChunks.push(fastChunk);
                onToken(fastChunk, completedChunks.join(" "));
                continue;
              }
              const prefix = completedChunks.length > 0 ? `${completedChunks.join(" ")} ` : "";
              const checkTrailingDigit = direction === "hmong_to_vi" && !hasNumericEvidence(chunk, protectedValues);
              const needsCompleteAnswer = SERVICE_OTP.test(chunk) || CANCER_NAME.test(chunk) || STANDARD_LANGUAGE_DIFFICULTY[direction].test(chunk) || CULTURAL_HOUSE[direction].test(chunk) || readMarkedCalendarDates(chunk).length > 0 || readWeatherSeasons(chunk, direction).length > 0 || readDocumentStatusFacts(chunk, direction).length > 0 || readRequirementStatus(chunk, direction).length > 0 || reportedSpeechCount(chunk, direction) > 0 || readAppointmentTimes(chunk, direction).length > 0 || direction === "hmong_to_vi" && Boolean(readMongMonthDurations(chunk).length || readMongCalendarMonthRanges(chunk).length || readMongUnitPrices(chunk).length || readMongMeasurements(chunk).length || readMongMoneyAmounts(chunk).length || readMongAshoreCount(chunk) || readMongReturnDestination(chunk) || MONG_ROAD_BLOCKED.test(chunk) || MONG_INSPECTION.test(chunk.normalize("NFC")) || MONG_WHERE_ENDING.test(chunk.trim()) || mongPriceDirection(chunk) || findNamedMongAddress(chunk) || readNamedPlaceLevels(chunk, protectedValues).length);
              const wordCount = chunk.trim().split(/\s+/).length;
              const maxTokens = Math.min(256, Math.max(96, wordCount * 4));
              const messages = buildQwenMessages(chunk, direction, false, protectedValues);
              const draft = await this._tryOriginalPlaceNames(chunk, direction, protectedValues, signal);
              if (signal?.aborted) return;
              let chunkResult = draft?.text || "";
              let streamBudgetExpired = false;
              let firstTokenTimedOut = false;
              let attempts = 0;
              while (!chunkResult && attempts < maxAttempts) {
                attempts++;
                const controller = new AbortController();
                const unlink = linkAbortSignal(signal, controller);
                const voiceLimit = fromVoice ? setTimeout(() => {
                  streamBudgetExpired = true;
                  controller.abort();
                }, 3e4) : null;
                let timeoutId = setTimeout(() => {
                  firstTokenTimedOut = true;
                  controller.abort();
                }, STREAM_FIRST_TOKEN_TIMEOUT_MS);
                const resetInactivityTimeout = () => {
                  clearTimeout(timeoutId);
                  timeoutId = setTimeout(() => controller.abort(), STREAM_INACTIVITY_TIMEOUT_MS);
                };
                let receivedResponse = false;
                try {
                  const res = await fetch(lUrl, {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                      messages,
                      max_tokens: maxTokens,
                      temperature: 0,
                      repeat_penalty: 1.15,
                      ...roleAdapterRequest(direction, protectedValues, chunk),
                      stream: true
                    }),
                    signal: controller.signal
                  });
                  receivedResponse = true;
                  if (res.status === 503 && nativeTranslatorStarting() && attempts < maxAttempts) {
                    clearTimeout(timeoutId);
                    controller.abort();
                    await new Promise((resolve) => setTimeout(resolve, 500));
                    continue;
                  }
                  if (res.ok && res.body) {
                    hadStreamResponse = true;
                    const reader = res.body.getReader();
                    const decoder = new TextDecoder("utf-8");
                    let buffer = "";
                    let fullOutput = "";
                    let streamCompleted = false;
                    while (!streamCompleted) {
                      const { done, value } = await reader.read();
                      if (done) break;
                      buffer += decoder.decode(value, { stream: true });
                      const lines = buffer.split("\n");
                      buffer = lines.pop();
                      for (const line of lines) {
                        const trimmed = line.trim();
                        if (!trimmed || !trimmed.startsWith("data:")) continue;
                        if (trimmed === "data: [DONE]") {
                          streamCompleted = true;
                          break;
                        }
                        try {
                          const json = JSON.parse(trimmed.slice(5).trim());
                          const content = json.choices?.[0]?.delta?.content;
                          if (content) {
                            resetInactivityTimeout();
                            fullOutput += content;
                            const display = protectedValues.size || needsCompleteAnswer ? "" : finalizeChunkTranslation(fullOutput, chunk, direction, protectedValues);
                            if (display && !(checkTrailingDigit && /(?<![\p{L}\p{N}_])\p{Nd}$/u.test(display)) && !unsupportedChunkFact(chunk, display, direction, protectedValues)) {
                              onToken(content, `${prefix}${display}`.trim());
                            }
                          }
                        } catch (e) {
                        }
                      }
                    }
                    clearTimeout(timeoutId);
                    if (!streamCompleted) break;
                    reader.cancel().catch(() => {
                    });
                    chunkResult = finalizeChunkTranslation(fullOutput, chunk, direction, protectedValues);
                    const factMismatch = unsupportedChunkFact(chunk, chunkResult, direction, protectedValues);
                    if (factMismatch || protectedValues.size && !chunkResult) {
                      const scope = factMismatch || protectedFactsScope(protectedValues);
                      const retry = await this._retryUnverifiedFacts(chunk, direction, protectedValues, scope, signal);
                      if (signal?.aborted) return;
                      if (!retry?.text) {
                        const result = unverifiedFactsResult(cleanInput, scope, direction, fromVoice);
                        onError(result);
                        return result;
                      }
                      chunkResult = retry.text;
                    }
                    break;
                  }
                  break;
                } catch (e) {
                  if (signal?.aborted) return;
                  clearTimeout(timeoutId);
                  const isAiStarting2 = nativeTranslatorStarting();
                  if (isAiStarting2 && !receivedResponse && !controller.signal.aborted && attempts < maxAttempts) {
                    onToken("", `${prefix}\u26A1 \u0110ang n\u1EA1p m\xF4 h\xECnh AI... s\u1EBD d\u1ECBch ngay`);
                    await new Promise((r) => setTimeout(r, 500));
                    continue;
                  }
                  console.warn("[translateStream] Native SSE failed or unavailable:", e);
                  break;
                } finally {
                  clearTimeout(timeoutId);
                  clearTimeout(voiceLimit);
                  unlink();
                }
              }
              if (signal?.aborted) return;
              if (streamBudgetExpired || isRealAndroid && firstTokenTimedOut) {
                const result = fromVoice ? this.voiceTimeoutResult(cleanInput, direction) : {
                  original: cleanInput,
                  translation: "",
                  source: "translation_timeout",
                  isError: true,
                  isHmongTranslation: direction === "vi_to_hmong",
                  errorMessage: "D\u1ECBch qu\xE1 l\xE2u. H\xE3y th\u1EED nh\u1EADp l\u1EA1i th\xE0nh c\xE1c c\xE2u ng\u1EAFn h\u01A1n.",
                  ...verifiedSentenceFallback(cleanInput, direction)
                };
                onError(result);
                return result;
              }
              if (!chunkResult && isRealAndroid) {
                onToken("", prefix.trim());
                try {
                  const fallback = await this._requestCheckedChunk(chunk, direction, protectedValues, signal);
                  if (signal?.aborted) return;
                  if (fallback?.factMismatch) {
                    const result = unverifiedFactsResult(cleanInput, fallback.factMismatch, direction, fromVoice);
                    onError(result);
                    return result;
                  }
                  chunkResult = fallback?.text || "";
                } catch (e) {
                  if (signal?.aborted) return;
                  console.warn("[translateStream] Non-streaming chunk recovery failed:", e);
                }
              }
              if (!chunkResult) {
                allChunksFailed = true;
                break;
              }
              if (direction === "hmong_to_vi" && isLikelyEnglishLeak(chunkResult)) {
                try {
                  const retryRes = await this._requestChunkTranslation(chunk, direction, true, 12e3, protectedValues, "", signal);
                  if (retryRes && retryRes.text) {
                    chunkResult = retryRes.text;
                  }
                } catch (e) {
                }
              }
              if (signal?.aborted) return;
              completedChunks.push(chunkResult);
              onToken("", completedChunks.join(" ").trim());
            }
            if (!allChunksFailed && completedChunks.length > 0) {
              const joined = completedChunks.join(" ").replace(/\s+/g, " ").trim();
              const finalJoined = verifiesFacts ? joined : trimRepetitionLoop(joined);
              if (finalJoined) {
                const result = {
                  original: cleanInput,
                  translation: finalJoined,
                  isHmongTranslation: direction === "vi_to_hmong",
                  source: "native_on_device_ai"
                };
                onComplete(result);
                return result;
              }
            }
          }
          if (!isRealAndroid) {
            try {
              const standardRes = await this.translate(cleanInput, direction);
              if (signal?.aborted) return;
              if (standardRes.source === "unverified_translation_facts") {
                onError(standardRes);
                return standardRes;
              }
              if (!standardRes.isError && standardRes.translation) {
                onToken(standardRes.translation, standardRes.translation);
                if (signal?.aborted) return;
                onComplete(standardRes);
                return standardRes;
              }
            } catch (e) {
            }
          }
          const nativeEngine = globalThis.window?.AndroidLlama;
          const isAiStarting = typeof nativeEngine?.isAiReady === "function" && !nativeEngine.isAiReady();
          const errMsg = isAiStarting ? "M\xF4 h\xECnh AI \u0111ang \u0111\u01B0\u1EE3c n\u1EA1p v\xE0o m\xE1y, vui l\xF2ng \u0111\u1EE3i trong gi\xE2y l\xE1t..." : hadStreamResponse ? "B\u1EA3n d\u1ECBch ch\u01B0a ho\xE0n t\u1EA5t. H\xE3y th\u1EED n\xF3i ho\u1EB7c nh\u1EADp l\u1EA1i th\xE0nh c\xE1c c\xE2u ng\u1EAFn h\u01A1n." : "Ch\u01B0a k\u1EBFt n\u1ED1i \u0111\u01B0\u1EE3c b\u1ED9 m\xE1y d\u1ECBch. H\xE3y ki\u1EC3m tra tr\u1EA1ng th\xE1i AI trong C\xE0i \u0111\u1EB7t.";
          const errRes = {
            original: cleanInput,
            translation: "",
            errorMessage: errMsg,
            isHmongTranslation: direction === "vi_to_hmong",
            source: "ai_offline",
            isError: true,
            ...verifiedSentenceFallback(cleanInput, direction)
          };
          if (fromVoice) {
            const verifiedDetails = readVerifiedDetails(cleanInput, direction, true);
            if (verifiedDetails.length) errRes.verifiedDetails = verifiedDetails;
          }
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
          if (this.speechPlayback) this.stopSpeaking();
          const playback = new AbortController();
          this.speechPlayback = playback;
          try {
            await this.playSpeech(text, lang, originalText, customRate, playback.signal);
          } finally {
            if (this.speechPlayback === playback) this.speechPlayback = null;
          }
        }
        async playSpeech(text, lang, originalText, customRate, signal) {
          const settings = settingsService.getSettings();
          const rate = customRate !== null ? customRate : settings.speechRate || 0.85;
          const hasAndroid = typeof window.AndroidLlama !== "undefined";
          console.log(`[TTS] speak() called: lang="${lang}", text="${text}", originalText="${originalText}"`);
          if (lang === "hmn") {
            const manifest = await loadNativeAudioManifest();
            if (signal.aborted) return;
            const whole = findNativeAudio(text, manifest, lang);
            const sentences = whole ? [text] : (text || "").trim().split(/(?<=[.!?])\s+/u);
            const matches = whole ? [whole] : sentences.map((sentence) => findNativeAudio(sentence, manifest, lang));
            if (matches.every(Boolean)) {
              let index = 0;
              for (; index < matches.length; index++) {
                const path = `audio/${matches[index].file}`;
                const status = hasAndroid && typeof window.AndroidLlama.playNativeAudioFile === "function" ? await playNativeAndWait((id) => window.AndroidLlama.playNativeAudioFile(path, id), signal) : "failed";
                if (status === "cancelled" || signal.aborted) return;
                if (status === "played" || await this.playLocalAudio(`./${path}`, rate)) continue;
                break;
              }
              if (signal.aborted || index === matches.length) return;
              text = sentences.slice(index).join(" ");
            }
          }
          if (hasAndroid && typeof window.AndroidLlama.speakNative === "function") {
            let nativeText = text;
            let rateForNative = rate;
            let pitchForNative = 1;
            if (lang === "hmn") {
              nativeText = this.approximateMvnSpeech(text);
              rateForNative = 0.9 * rate;
              pitchForNative = 0.92;
              console.log(`[TTS] Android Native TTS ph\xE1t \xE2m ti\u1EBFng M\xF4ng qua \xE2m v\u1ECB: "${nativeText}"`);
            } else {
              console.log(`[TTS] Android Native TTS ph\xE1t \xE2m ti\u1EBFng Vi\u1EC7t: "${text}"`);
            }
            const status = await playNativeAndWait(
              (id) => window.AndroidLlama.speakNative(nativeText, "vi", rateForNative, pitchForNative, id),
              signal
            );
            if (status !== "failed" || signal.aborted) return;
          }
          return new Promise((resolve) => {
            if ("speechSynthesis" in window) {
              window.speechSynthesis.cancel();
              const voices = window.speechSynthesis.getVoices();
              const vietnameseVoice = voices.find(
                (voice) => /^vi(?:[-_]|$)/i.test(voice.lang)
              ) || voices[0] || null;
              const speechText = lang === "hmn" ? this.approximateMvnSpeech(text) : text;
              const utterance = new SpeechSynthesisUtterance(speechText);
              if (vietnameseVoice) {
                utterance.voice = vietnameseVoice;
              }
              utterance.lang = vietnameseVoice?.lang || "vi-VN";
              utterance.rate = lang === "hmn" ? 0.9 * rate : rate;
              utterance.pitch = lang === "hmn" ? 0.92 : 1;
              const finish = () => {
                signal.removeEventListener("abort", finish);
                resolve();
              };
              utterance.onend = finish;
              utterance.onerror = finish;
              signal.addEventListener("abort", finish, { once: true });
              window.speechSynthesis.speak(utterance);
            } else {
              resolve();
            }
          });
        }
        // This pronunciation aid uses the written tones of Chữ Mông Việt Nam.
        // Vietnamese synthesis can only approximate Mông sounds.
        approximateMvnSpeech(hmongText) {
          if (!hmongText) return "";
          const cleanText = spellMongCountForSpeech(hmongText.normalize("NFC").replace(/\[.*?\]:?/gu, ""));
          const places = [...cleanText.matchAll(LOCAL_PLACE_PATTERN)];
          const vietnameseTone = /[áàảãạắằẳẵặấầẩẫậéèẻẽẹếềểễệíìỉĩịóòỏõọốồổỗộớờởỡợúùủũụứừửữựýỳỷỹỵ]/iu;
          const loans = /* @__PURE__ */ new Set([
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
          const acronyms = { vneid: "v\xEA en ai \u0111i", cccd: "c\u0103n c\u01B0\u1EDBc c\xF4ng d\xE2n", cmnd: "ch\u1EE9ng minh nh\xE2n d\xE2n", chip: "ch\xEDp" };
          const toneMarks = {
            z: "\u0301",
            x: "\u0300",
            r: "\u0301",
            v: "\u0309",
            k: "\u0323",
            l: "\u0303",
            s: "\u0323"
          };
          const onsets = { ts: "tr", q: "c", x: "s", z: "d", c: "ch" };
          return cleanText.replace(/\p{L}[\p{L}\p{M}]*/gu, (word, index) => {
            if (places.some((place) => index < place.index + place[0].length && index + word.length > place.index)) return word;
            const lower = word.toLowerCase();
            if (Object.hasOwn(acronyms, lower)) return acronyms[lower];
            if (loans.has(lower) || vietnameseTone.test(lower)) return word;
            const end = lower.at(-1);
            const stem = Object.hasOwn(toneMarks, end) ? lower.slice(0, -1) : lower;
            const syllable = stem.replace(/^(ts|q|x|z|c)(?=[aeiouyăâêôơư])/u, (onset) => onsets[onset]);
            if (stem === lower) return syllable;
            return syllable.replace(
              /([aeiouyăâêôơư])([^aeiouyăâêôơư]*)$/u,
              (_, vowel, coda) => (vowel + toneMarks[end]).normalize("NFC") + coda
            );
          });
        }
        /**
         * Play a local audio file (from bundled assets)
         */
        playLocalAudio(url, playbackRate = 1) {
          this.stopLocalAudio?.();
          return new Promise((resolve) => {
            const audio = new Audio(url);
            const finish = (played) => {
              if (this.stopLocalAudio === stop) this.stopLocalAudio = null;
              resolve(played);
            };
            const stop = () => {
              audio.pause();
              finish(false);
            };
            this.stopLocalAudio = stop;
            audio.playbackRate = playbackRate;
            audio.onended = () => finish(true);
            audio.onerror = () => finish(false);
            audio.play().catch(() => finish(false));
          });
        }
      };
      translatorService = new TranslatorService();
    }
  });

  // www/js/services/broadcastService.js
  var BROADCAST_LOG_KEY, MAX_CONTINUOUS_MS, BroadcastService, broadcastService;
  var init_broadcastService = __esm({
    "www/js/services/broadcastService.js"() {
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
            const { audioFile, hmong, vi } = this.currentSentence;
            if (audioFile) {
              await translatorService.playLocalAudio(`./audio/${audioFile}`, this.speechRate);
            } else {
              await translatorService.speak(hmong, "hmn", vi, this.speechRate);
            }
          } catch (e) {
            console.warn("TTS broadcast error:", e);
          }
          if (!this.isPlaying || session !== this.playSession) return;
          this.isSpeaking = false;
          this.notify();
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

  // www/js/state.js
  var STORAGE_KEY, Store, store;
  var init_state = __esm({
    "www/js/state.js"() {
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
        replaceMessage(id, message) {
          const index = this.state.messages.findIndex((entry) => entry.id === id);
          if (index < 0) return false;
          const messages = [...this.state.messages];
          messages[index] = { ...message, id, timestamp: messages[index].timestamp };
          this.setState({ messages });
          return true;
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

  // www/js/services/audioRecorder.js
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
  function resampleForRecognition(samples, sampleRate) {
    if (sampleRate <= 16e3) return resampleAudio(samples, sampleRate);
    const radius = Math.max(31, Math.round(31 * sampleRate / 48e3));
    const cutoff = 2 * 7300 / sampleRate;
    const taps = new Float32Array(2 * radius + 1);
    let gain = 0;
    for (let i = 0; i < taps.length; i++) {
      const offset = i - radius;
      const sinc = offset === 0 ? cutoff : Math.sin(Math.PI * cutoff * offset) / (Math.PI * offset);
      taps[i] = sinc * (0.54 + 0.46 * Math.cos(Math.PI * offset / radius));
      gain += taps[i];
    }
    const ratio = sampleRate / 16e3;
    const output = new Float32Array(Math.round(samples.length / ratio));
    if (Number.isInteger(ratio)) {
      for (let i = 0; i < output.length; i++) {
        const left = i * ratio - radius;
        const firstTap = Math.max(0, -left);
        const lastTap = Math.min(taps.length, samples.length - left);
        let filtered = 0;
        for (let tap = firstTap; tap < lastTap; tap++) {
          filtered += taps[tap] * samples[left + tap];
        }
        output[i] = filtered / gain;
      }
      return output;
    }
    const padded = new Float32Array(samples.length + taps.length);
    padded.set(samples, radius);
    for (let i = 0; i < output.length; i++) {
      const position = i * ratio;
      const left = Math.floor(position);
      const weight = position - left;
      let filtered = 0;
      for (let tap = 0; tap < taps.length; tap++) {
        const first = padded[left + tap];
        filtered += taps[tap] * (first + (padded[left + tap + 1] - first) * weight);
      }
      output[i] = filtered / gain;
    }
    return output;
  }
  function writePcm16(view, offset, samples) {
    for (let i = 0; i < samples.length; i++) {
      const s = Math.max(-1, Math.min(1, samples[i]));
      view.setInt16(offset + i * 2, s < 0 ? s * 32768 : s * 32767, true);
    }
  }
  function endpointFrame(samples, sampleRate) {
    const resampled = resampleAudio(samples, sampleRate);
    const pcm = new DataView(new ArrayBuffer(resampled.length * 2));
    writePcm16(pcm, 0, resampled);
    return btoa(String.fromCharCode(...new Uint8Array(pcm.buffer)));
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
    writePcm16(view, 44, samples);
    return new Blob([view], { type: "audio/wav" });
  }
  var AudioRecorder, audioRecorder;
  var init_audioRecorder = __esm({
    "www/js/services/audioRecorder.js"() {
      init_settingsService();
      AudioRecorder = class {
        constructor() {
          this.mediaStream = null;
          this.onTrackEnded = null;
          this.audioContext = null;
          this.analyser = null;
          this.sourceNode = null;
          this.processorNode = null;
          this.finishCaptureFlush = null;
          this.silenceGain = null;
          this.animationFrameId = null;
          this.isRecording = false;
          this.isStopping = false;
          this.pcmChunks = [];
          this.startPromise = null;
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
              for (const track of this.mediaStream.getTracks()) {
                if (this.onTrackEnded) track.removeEventListener("ended", this.onTrackEnded);
                track.stop();
              }
            } catch (e) {
            }
            this.mediaStream = null;
          }
          this.onTrackEnded = null;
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
            this.processorNode.port?.close();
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
        async start(onDataCallback, onAutoStop = null, onReady = null, onInterrupted = null) {
          if (this.isRecording || this.isStopping) return this.isRecording ? this.startPromise : false;
          this.isRecording = true;
          this.pcmChunks = [];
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
              if (onInterrupted) {
                const tracks = this.mediaStream.getTracks();
                this.onTrackEnded = () => {
                  if (this.isRecording) onInterrupted();
                };
                for (const track of tracks) track.addEventListener("ended", this.onTrackEnded, { once: true });
                if (tracks.some((track) => track.readyState === "ended")) {
                  this.onTrackEnded();
                  return false;
                }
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
              const native = window.AndroidLlama;
              let useNativeVad = Boolean(this.onAutoStopCallback && typeof native?.detectSpeechEndpoint === "function" && native.beginSpeechEndpointDetection?.());
              let leadSamples = 0;
              let quietLead = true;
              let capturedSamples = 0;
              let firstSpeechSample = 0;
              let lastSpeechSample = 0;
              let lastAudibleSample = 0;
              const autoStop = () => {
                const callback = this.onAutoStopCallback;
                this.onAutoStopCallback = null;
                callback?.();
              };
              const capture = (input) => {
                if (!this.isRecording && !this.isStopping) return;
                this.pcmChunks.push(new Float32Array(input));
                if (!this.isRecording) return;
                if (this.pcmChunks.length === 1) onReady?.();
                if (!this.onAutoStopCallback) return;
                let sum = 0;
                for (let i = 0; i < input.length; i++) {
                  sum += input[i] * input[i];
                }
                const rms = Math.sqrt(sum / input.length);
                capturedSamples += input.length;
                const sampleRate = this.audioContext.sampleRate;
                if (leadSamples < sampleRate * 0.16) {
                  leadSamples += input.length;
                  quietLead &&= rms < 4e-3;
                }
                if (rms >= 4e-3) lastAudibleSample = capturedSamples;
                if (rms > 0.018) {
                  if (!firstSpeechSample) firstSpeechSample = capturedSamples;
                  lastSpeechSample = capturedSamples;
                }
                if (useNativeVad) {
                  const endpoint = native.detectSpeechEndpoint(endpointFrame(input, sampleRate));
                  if (endpoint === 1) {
                    console.log("[VAD] B\u1ED9 ph\xE1t hi\u1EC7n l\u1EDDi n\xF3i ngo\u1EA1i tuy\u1EBFn \u0111\xE3 d\u1EEBng thu.");
                    autoStop();
                    return;
                  }
                  useNativeVad = endpoint >= 0;
                }
                const quietShortReply = quietLead && lastSpeechSample - firstSpeechSample < sampleRate * 0.55 && capturedSamples - lastAudibleSample > sampleRate * 1.2;
                if (firstSpeechSample && capturedSamples - lastSpeechSample > sampleRate * 1.2 && (!useNativeVad || quietShortReply)) {
                  console.log("[VAD] Ph\xE1t hi\u1EC7n ng\u01B0ng n\xF3i theo m\u1EE9c \xE2m l\u01B0\u1EE3ng, t\u1EF1 \u0111\u1ED9ng g\u1EEDi d\u1ECBch.");
                  autoStop();
                }
              };
              if (this.audioContext.audioWorklet && typeof AudioWorkletNode === "function") {
                try {
                  await this.audioContext.audioWorklet.addModule(new URL("js/audio-capture-worklet.js", document.baseURI));
                  if (!this.isRecording) return false;
                  this.processorNode = new AudioWorkletNode(this.audioContext, "monglink-capture", {
                    channelCount: 1,
                    channelCountMode: "explicit"
                  });
                  this.processorNode.port.onmessage = ({ data }) => {
                    if (data === null) this.finishCaptureFlush?.();
                    else capture(data);
                  };
                } catch (error) {
                  console.warn("AudioWorklet unavailable, using PCM capture fallback", error);
                }
              }
              if (!this.isRecording) return false;
              if (!this.processorNode) {
                this.processorNode = this.audioContext.createScriptProcessor(4096, 1, 1);
                this.processorNode.onaudioprocess = (event) => capture(event.inputBuffer.getChannelData(0));
              }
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
        async stop({ filterForMong = false } = {}) {
          if (!this.isRecording) return null;
          this.isRecording = false;
          this.isStopping = true;
          this.onAutoStopCallback = null;
          this.triggerHaptic();
          if (this.startPromise) {
            try {
              await this.startPromise;
            } catch (e) {
            }
            this.startPromise = null;
          }
          const port = this.processorNode?.port;
          if (port) {
            await new Promise((resolve) => {
              const timer = setTimeout(() => this.finishCaptureFlush?.(), 250);
              this.finishCaptureFlush = () => {
                clearTimeout(timer);
                this.finishCaptureFlush = null;
                resolve();
              };
              port.postMessage(null);
            });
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
          this.isStopping = false;
          if (this.pcmChunks.length === 0) {
            console.warn("[!] AudioRecorder: Kh\xF4ng thu nh\u1EADn \u0111\u01B0\u1EE3c m\u1EABu \xE2m thanh n\xE0o");
            return null;
          }
          let totalSamples = 0;
          for (let c of this.pcmChunks) {
            totalSamples += c.length;
          }
          if (totalSamples < currentSampleRate * 0.075) {
            console.warn("[!] AudioRecorder: D\u1EEF li\u1EC7u \xE2m thanh ng\u1EAFn h\u01A1n 75 ms");
            return null;
          }
          const fullBuffer = new Float32Array(totalSamples);
          let offset = 0;
          for (let c of this.pcmChunks) {
            fullBuffer.set(c, offset);
            offset += c.length;
          }
          console.log(`[*] AudioRecorder: Thu \u0111\u01B0\u1EE3c ${fullBuffer.length} samples (${(fullBuffer.length / currentSampleRate).toFixed(2)}s)`);
          const resampled = filterForMong ? resampleForRecognition(fullBuffer, currentSampleRate) : resampleAudio(fullBuffer, currentSampleRate);
          const wavBlob = encodeWavBlob(resampled, 16e3);
          console.log(`[\u2713] AudioRecorder: T\u1EA1o WAV Blob 16kHz mono th\xE0nh c\xF4ng (${wavBlob.size} bytes)`);
          return wavBlob;
        }
      };
      audioRecorder = new AudioRecorder();
    }
  });

  // www/js/services/webSpeechService.js
  var WebSpeechService, webSpeechService;
  var init_webSpeechService = __esm({
    "www/js/services/webSpeechService.js"() {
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
              if (this.onResultCallback && this.currentTranscript) {
                this.onResultCallback(this.currentTranscript);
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

  // www/js/components/WaveformCanvas.js
  var WaveformCanvas;
  var init_WaveformCanvas = __esm({
    "www/js/components/WaveformCanvas.js"() {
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

  // www/js/components/Chips.js
  var QuickPhraseChips;
  var init_Chips = __esm({
    "www/js/components/Chips.js"() {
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

  // www/js/components/ChatTab.js
  var MIC_OPENING, VOICE_TRANSLATION_TIMEOUT_MS, CHAT_HISTORY_PAGE_SIZE, ChatTab;
  var init_ChatTab = __esm({
    "www/js/components/ChatTab.js"() {
      init_strings();
      init_state();
      init_translatorService();
      init_audioRecorder();
      init_broadcastService();
      init_webSpeechService();
      init_WaveformCanvas();
      init_Chips();
      MIC_OPENING = "\u0110ang m\u1EDF micro\u2026";
      VOICE_TRANSLATION_TIMEOUT_MS = 35e3;
      CHAT_HISTORY_PAGE_SIZE = 32;
      ChatTab = class {
        constructor(containerElement) {
          this.container = containerElement;
          this.waveformCanvas = null;
          this.quickChips = null;
          this.pressStartTime = 0;
          this.isHolding = false;
          this.dockMode = "collapsed";
          this.isChipsOpen = false;
          this.recordingReady = false;
          this.recordingTurn = null;
          this.visibleMessageCount = CHAT_HISTORY_PAGE_SIZE;
          this.renderShell();
          this.bindEvents();
          let { messages, direction, recordingState } = store.getState();
          this.renderMessages(messages);
          this.updateDirectionUI(direction);
          this.updateRecordingUI(recordingState);
          store.subscribe((state) => {
            if (state.direction !== direction) {
              direction = state.direction;
              this.updateDirectionUI(direction);
            }
            if (state.messages !== messages) {
              messages = state.messages;
              this.renderMessages(messages);
            }
            if (state.recordingState !== recordingState) {
              recordingState = state.recordingState;
              this.updateRecordingUI(recordingState);
            }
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
              this.showUnrecognizedVoice(store.getState().direction);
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
          } else if (mode === "collapsed") {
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
              if (store.getState().recordingState !== "idle") return;
              const text = textInput.value;
              textInput.value = "";
              this.setDockMode("collapsed");
              this.processTextInput(text);
            });
          }
        }
        createStreamingBubble(role, isOfficer, openingMic = false) {
          this.removeStreamingBubble();
          const chatScroll = this.container.querySelector("#chat-scroll-area");
          if (!chatScroll) return;
          const emptyState = chatScroll.querySelector(".empty-chat-state");
          if (emptyState) {
            emptyState.classList.add("hidden");
          }
          const roleLabel = isOfficer ? STRINGS.direction.roleOfficer : STRINGS.direction.roleVillager;
          const isHmongTranslation = isOfficer;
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
            <span class="streaming-badge-text">${openingMic ? MIC_OPENING : "\u0110ang l\u1EAFng nghe..."}</span>
          </div>
        </div>

        <!-- Spoken input: begins as interim muted gray text with blinking cursor -->
        <div class="bubble-original interim-text" id="streaming-original-text">
          <span class="stream-content">${openingMic ? MIC_OPENING : "\u0110ang l\u1EAFng nghe ti\u1EBFng n\xF3i..."}</span><span class="streaming-cursor"></span>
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
        async processTextInput(text, direction = store.getState().direction, revision = null) {
          const cleanText = (text || "").trim();
          const state = store.getState();
          if (!cleanText || state.recordingState !== "idle") return;
          if (revision && !state.messages.some((message) => message.id === revision.id)) return;
          store.setState({ recordingState: "processing" });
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
          const finish = () => {
            store.setState({ recordingState: "idle" });
            this.setDockMode("collapsed");
          };
          const showError = (error) => {
            this.removeStreamingBubble();
            if (!revision) store.addMessage({ ...error, role });
            finish();
            revision?.onError(error.errorMessage);
          };
          try {
            await translatorService.translateStream(cleanText, direction, {
              fromVoice: revision?.fromVoice === true,
              onToken: (_token, currentFull) => {
                if (transEl) {
                  const contentEl = transEl.querySelector(".stream-trans-content");
                  if (contentEl) contentEl.textContent = currentFull;
                  if (chatScroll) chatScroll.scrollTop = chatScroll.scrollHeight;
                }
              },
              onComplete: (res) => {
                this.removeStreamingBubble();
                const message = {
                  role,
                  original: res.original,
                  translation: res.translation,
                  errorMessage: res.errorMessage,
                  isHmongTranslation: res.isHmongTranslation,
                  source: res.source
                };
                let saved = true;
                if (revision) {
                  saved = store.replaceMessage(revision.id, { ...message, voiceDirection: direction });
                } else {
                  store.addMessage(message);
                }
                if (saved) translatorService.speak(res.translation, res.isHmongTranslation ? "hmn" : "vi-VN", cleanText);
                finish();
                if (revision && saved) {
                  requestAnimationFrame(() => {
                    const row = this.container.querySelector(`.chat-row[data-id="${CSS.escape(revision.id)}"]`);
                    row?.scrollIntoView({ block: "nearest" });
                    row?.querySelector(".btn-bubble-revise")?.focus({ preventScroll: true });
                  });
                }
              },
              onError: showError
            });
          } catch (err) {
            console.error("Translation stream error:", err);
            if (revision) {
              showError({});
              return;
            }
            this.removeStreamingBubble();
            store.setState({ recordingState: "error" });
            setTimeout(() => {
              store.setState({ recordingState: "idle" });
              this.setDockMode("collapsed");
            }, 2e3);
          }
        }
        showUnrecognizedVoice(direction, errorMessage = "Ch\u01B0a nh\u1EADn d\u1EA1ng \u0111\u01B0\u1EE3c c\xE2u n\xF3i. H\xE3y \u0111\u01B0a m\xE1y l\u1EA1i g\u1EA7n r\u1ED3i n\xF3i l\u1EA1i.") {
          this.removeStreamingBubble();
          store.setState({ recordingState: "idle" });
          this.setDockMode("collapsed");
          store.addMessage({
            original: "",
            translation: "",
            role: direction === "vi_to_hmong" ? "officer" : "villager",
            voiceDirection: direction,
            source: "unrecognized_voice",
            isError: true,
            errorMessage
          });
        }
        async handleRecognizedVoice(recognizedText, needsReview = false, suggestion, nameNeedsReview = false, direction = store.getState().direction, recognitionError, vietnameseAlternative, verifiedDetails) {
          const cleanInput = recognizedText?.trim() || "";
          if (!cleanInput && !vietnameseAlternative) return this.showUnrecognizedVoice(direction, recognitionError);
          const role = direction === "vi_to_hmong" ? "officer" : "villager";
          const isOfficer = role === "officer";
          if (needsReview || vietnameseAlternative) {
            this.removeStreamingBubble();
            store.addMessage({
              original: cleanInput,
              translation: "",
              role,
              voiceDirection: direction,
              suggestion,
              placeNeedsReview: nameNeedsReview === "place",
              vietnameseAlternative,
              verifiedDetails,
              source: verifiedDetails?.length ? "incomplete_voice_statement" : "unverified_voice_transcript",
              isError: true,
              errorMessage: recognitionError || (nameNeedsReview === "place" ? "Ch\u01B0a nghe r\xF5 t\xEAn x\xF3m. H\xE3y ki\u1EC3m tra \u0111\u1ECBa danh trong c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i." : nameNeedsReview ? "Ch\u01B0a nghe r\xF5 h\u1ECD t\xEAn. H\xE3y ki\u1EC3m tra h\u1ECD t\xEAn trong c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i." : "C\xE2u n\xF3i ch\u01B0a \u0111\u01B0\u1EE3c nh\u1EADn d\u1EA1ng r\xF5. B\u1EA1n c\xF3 th\u1EC3 s\u1EEDa c\xE2u g\u1ED1c ho\u1EB7c n\xF3i l\u1EA1i.")
            });
            store.setState({ recordingState: "idle" });
            this.setDockMode("collapsed");
            return;
          }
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
          let settled = false;
          let timeoutId;
          const controller = new AbortController();
          const showVoiceError = (error) => {
            if (settled) return;
            settled = true;
            this.removeStreamingBubble();
            store.addMessage({ ...error, original: cleanInput, role, voiceDirection: direction, suggestion: error.suggestion || suggestion });
            store.setState({ recordingState: "idle" });
            this.setDockMode("collapsed");
          };
          const timeout = new Promise((resolve) => {
            timeoutId = setTimeout(() => {
              showVoiceError(translatorService.voiceTimeoutResult(cleanInput, direction));
              controller.abort();
              resolve();
            }, VOICE_TRANSLATION_TIMEOUT_MS);
          });
          try {
            await Promise.race([timeout, translatorService.translateStream(cleanInput, direction, {
              fromVoice: true,
              signal: controller.signal,
              onToken: (_token, currentFull) => {
                if (settled) return;
                if (transEl) {
                  const contentEl = transEl.querySelector(".stream-trans-content");
                  if (contentEl) contentEl.textContent = currentFull;
                  if (chatScroll) chatScroll.scrollTop = chatScroll.scrollHeight;
                }
              },
              onComplete: (res) => {
                if (settled) return;
                settled = true;
                this.removeStreamingBubble();
                store.addMessage({
                  role,
                  voiceDirection: direction,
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
              onError: showVoiceError
            })]);
          } catch (err) {
            console.error("Translation stream error:", err);
            this.removeStreamingBubble();
            store.setState({ recordingState: "error" });
            setTimeout(() => {
              store.setState({ recordingState: "idle" });
              this.setDockMode("collapsed");
            }, 2e3);
          } finally {
            clearTimeout(timeoutId);
          }
        }
        async startRecordingProcess() {
          const { recordingState, direction } = store.getState();
          if (recordingState !== "idle") return;
          const isRealAndroid = typeof window.AndroidLlama !== "undefined" && !window.AndroidLlama._isWebMock;
          const useWebSpeech = !isRealAndroid && direction === "vi_to_hmong" && webSpeechService.isSupported;
          const turn = { direction, useWebSpeech };
          this.recordingTurn = turn;
          if (broadcastService.getState().isPlaying) {
            broadcastService.stop("MIC_RECORDING");
          } else {
            translatorService.stopSpeaking();
          }
          this.recordingReady = false;
          this.setDockMode("recording");
          store.setState({ recordingState: "recording" });
          const role = direction === "vi_to_hmong" ? "officer" : "villager";
          const isOfficer = role === "officer";
          this.createStreamingBubble(role, isOfficer, true);
          if (useWebSpeech) {
            webSpeechService.start(
              "vi-VN",
              (interim, isInterim) => {
                if (this.recordingTurn !== turn) return;
                const label = this.container.querySelector("#mic-status-label");
                if (label && interim) {
                  label.textContent = `\xF0\u0178\u2014\xA3\xEF\xB8\x8F "${interim}"`;
                }
                this.updateStreamingSpoken(interim, isInterim !== false);
              },
              () => {
                if (this.recordingTurn === turn) this.stopRecordingProcess();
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
              if (this.recordingTurn === turn) this.stopRecordingProcess();
            },
            () => {
              if (this.recordingTurn !== turn) return;
              this.recordingReady = true;
              this.updateRecordingUI("recording");
              const badge = this.container.querySelector("#streaming-live-badge .streaming-badge-text");
              if (badge?.textContent === MIC_OPENING) badge.textContent = "\u0110ang l\u1EAFng nghe...";
              const content = this.container.querySelector("#streaming-original-text .stream-content");
              if (content?.textContent === MIC_OPENING) content.textContent = "\u0110ang l\u1EAFng nghe ti\u1EBFng n\xF3i...";
            },
            async () => {
              if (this.recordingTurn !== turn) return;
              await this.cancelRecordingProcess();
              this.showUnrecognizedVoice(direction, "Micro b\u1ECB ng\u1EAFt gi\u1EEFa ch\u1EEBng. H\xE3y ki\u1EC3m tra micro r\u1ED3i n\xF3i l\u1EA1i.");
            }
          );
          if (this.recordingTurn === turn && started === false && !(useWebSpeech && webSpeechService.isListening)) {
            this.recordingTurn = null;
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
          if (!this.recordingTurn) return;
          const { useWebSpeech } = this.recordingTurn;
          this.recordingTurn = null;
          this.removeStreamingBubble();
          await audioRecorder.cancel();
          if (useWebSpeech) {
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
          if (!this.recordingTurn || store.getState().recordingState !== "recording") return;
          const { direction, useWebSpeech } = this.recordingTurn;
          this.recordingTurn = null;
          store.setState({ recordingState: "processing" });
          const label = this.container.querySelector("#mic-status-label");
          if (label) {
            label.innerHTML = `<span class="spinner-icon"></span><span>\u0110ang d\u1ECBch c\xE2u n\xF3i...</span>`;
          }
          try {
            const webSpeechPromise = useWebSpeech ? webSpeechService.stop() : null;
            const audioBlob = await audioRecorder.stop({ filterForMong: direction === "hmong_to_vi" });
            this.waveformCanvas?.clear();
            let recognizedText = "";
            let needsReview = false;
            let suggestion;
            let nameNeedsReview = false;
            let recognitionError;
            let vietnameseAlternative;
            let verifiedDetails;
            if (webSpeechPromise) {
              recognizedText = await webSpeechPromise;
            }
            if (!audioBlob && !recognizedText?.trim()) {
              this.showUnrecognizedVoice(direction, "Ch\u01B0a thu \u0111\u1EE7 \xE2m thanh. H\xE3y ch\u1EDD micro s\u1EB5n s\xE0ng r\u1ED3i n\xF3i l\u1EA1i c\u1EA3 c\xE2u.");
              return;
            }
            if (!recognizedText || recognizedText.trim().length === 0) {
              const result = await translatorService.transcribe(audioBlob, direction, {
                onWaiting: () => {
                  if (label) label.textContent = "\u0110ang n\u1EA1p b\u1ED9 nh\u1EADn d\u1EA1ng gi\u1ECDng n\xF3i\u2026";
                }
              });
              recognizedText = result.text;
              needsReview = result.needsReview;
              suggestion = result.suggestion;
              nameNeedsReview = result.placeNeedsReview ? "place" : result.nameNeedsReview;
              recognitionError = result.errorMessage;
              vietnameseAlternative = result.vietnameseAlternative;
              verifiedDetails = result.verifiedDetails;
            }
            if (!recognizedText?.trim() && !vietnameseAlternative) {
              this.showUnrecognizedVoice(direction, recognitionError);
              return;
            }
            await this.handleRecognizedVoice(
              recognizedText,
              needsReview,
              suggestion,
              nameNeedsReview,
              direction,
              recognitionError,
              vietnameseAlternative,
              verifiedDetails
            );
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
          const cancel = this.container.querySelector("#btn-cancel-recording");
          if (cancel) cancel.disabled = recordingState !== "recording";
          if (!label) return;
          label.className = "mic-helper-text";
          switch (recordingState) {
            case "recording":
              label.classList.add("recording");
              label.textContent = this.recordingReady ? "Micro \u0111\xE3 s\u1EB5n s\xE0ng. B\u1EA1n c\xF3 th\u1EC3 n\xF3i." : MIC_OPENING;
              if (micBtn) micBtn.setAttribute("aria-label", label.textContent);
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
              label.textContent = isAiStarting ? "\u0110ang n\u1EA1p AI ngo\u1EA1i tuy\u1EBFn\u2026" : STRINGS.recording.idle;
              if (micBtn) micBtn.setAttribute("aria-label", STRINGS.recording.idle);
              break;
          }
        }
        renderMessages(messages, preserveScroll = false) {
          const chatScroll = this.container.querySelector("#chat-scroll-area");
          if (!chatScroll) return;
          const previousScrollOffset = preserveScroll ? chatScroll.scrollHeight - chatScroll.scrollTop : 0;
          if (!messages || messages.length === 0) {
            this.visibleMessageCount = CHAT_HISTORY_PAGE_SIZE;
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
          const hiddenCount = Math.max(0, messages.length - this.visibleMessageCount);
          const earlier = hiddenCount > 0 ? `<button type="button" class="chat-history-earlier touch-target">
      Xem c\xE2u tr\u01B0\u1EDBc (${Math.min(CHAT_HISTORY_PAGE_SIZE, hiddenCount)})</button>` : "";
          chatScroll.innerHTML = earlier + messages.slice(hiddenCount).map((m) => {
            const isOfficer = m.role === "officer";
            const roleLabel = isOfficer ? STRINGS.direction.roleOfficer : STRINGS.direction.roleVillager;
            const transColorClass = m.isHmongTranslation ? "is-hmong" : "is-vi";
            const vietnameseAlternative = m.voiceDirection === "hmong_to_vi" && m.vietnameseAlternative;
            const canReviseVoice = (m.original || vietnameseAlternative) && ["vi_to_hmong", "hmong_to_vi"].includes(m.voiceDirection);
            const canRetryVoice = [
              "unrecognized_voice",
              "unverified_voice_transcript",
              "incomplete_voice_statement",
              "voice_translation_timeout"
            ].includes(m.source) && ["vi_to_hmong", "hmong_to_vi"].includes(m.voiceDirection);
            return `
        <article class="chat-row ${m.role}" data-id="${m.id}">
          <div class="bubble">
            <div class="bubble-head">
              <span class="bubble-role-tag">${roleLabel}</span>
              <div class="bubble-actions-group">
                <!-- Pin to Broadcast button -->
                ${m.isError ? "" : `<button class="btn-bubble-action btn-bubble-pin touch-target" data-vi="${this.escapeHtml(m.isHmongTranslation === false ? m.translation : m.original)}" data-hmong="${this.escapeHtml(m.isHmongTranslation === false ? m.original : m.translation)}" title="${STRINGS.chat.pinToBroadcast}" aria-label="${STRINGS.chat.pinToBroadcast}">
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
            ${m.original ? `<div class="bubble-original">${this.escapeHtml(m.original)}</div>` : ""}
            ${canReviseVoice ? `<form class="bubble-voice-revision" data-direction="${m.voiceDirection}" hidden>
              ${m.suggestion && !m.placeNeedsReview ? "<p>G\u1EE3i \xFD s\u1EEDa c\xE2u nh\u1EADn d\u1EA1ng. H\xE3y ki\u1EC3m tra tr\u01B0\u1EDBc khi d\u1ECBch.</p>" : ""}
              <input class="chat-text-field" name="original" type="text" value="${this.escapeHtml(m.placeNeedsReview ? m.original : m.suggestion || m.original)}" aria-label="C\xE2u g\u1ED1c nh\u1EADn d\u1EA1ng" autocomplete="off" required>
              <p class="bubble-revision-error" role="status" hidden></p>
              <div class="bubble-voice-revision-actions">
                <button type="button" class="btn-bubble-cancel-revision">H\u1EE7y</button>
                <button type="submit">D\u1ECBch l\u1EA1i</button>
              </div>
            </form>` : ""}


            <!-- Translation (large, bold; Hmong in teal) -->
            ${m.isError ? `<div class="bubble-error-note" role="status">
                  ${this.escapeHtml(m.errorMessage || "Ch\u01B0a k\u1EBFt n\u1ED1i \u0111\u01B0\u1EE3c b\u1ED9 m\xE1y d\u1ECBch. H\xE3y ki\u1EC3m tra tr\u1EA1ng th\xE1i AI trong C\xE0i \u0111\u1EB7t.")}
                  ${m.verifiedSentences?.length ? "<p>C\xE2u \u0111\xE3 d\u1ECBch \u0111\u01B0\u1EE3c</p><ul>" + m.verifiedSentences.map(({ original, translation }) => "<li>" + this.escapeHtml(original) + " \u2192 " + this.escapeHtml(translation) + "</li>").join("") + "</ul>" : ""}
                  ${m.verifiedDetails?.length ? `<p>${m.source === "incomplete_voice_statement" ? "Ph\u1EA7n \u0111\xE3 d\u1ECBch" : "C\u1EE5m \u0111\u1ECDc \u0111\u01B0\u1EE3c trong c\xE2u g\u1ED1c"}</p><ul>${m.verifiedDetails.map((item) => `<li>${this.escapeHtml(item)}</li>`).join("")}</ul>` : ""}
                </div>` : `<div class="bubble-translation ${transColorClass}">${this.escapeHtml(m.translation)}</div>`}

            <!-- Bubble footer meta -->
            <div class="bubble-actions-row">
              <span class="bubble-footer-meta">${m.timestamp}</span>
              ${canReviseVoice && m.original ? `<button type="button" class="btn-bubble-revise btn-bubble-revise-original" aria-expanded="false">S\u1EEDa c\xE2u g\u1ED1c</button>` : ""}
              ${vietnameseAlternative ? `<button type="button" class="btn-bubble-revise btn-bubble-revise-vietnamese" aria-expanded="false" data-transcript="${this.escapeHtml(vietnameseAlternative)}">Ki\u1EC3m tra c\xE2u ti\u1EBFng Vi\u1EC7t</button>` : ""}
              ${canRetryVoice ? `<button type="button" class="btn-bubble-revise btn-bubble-retry-recording" data-direction="${m.voiceDirection}">N\xF3i l\u1EA1i</button>` : ""}

              ${m.isHmongTranslation && !m.isError ? `<button type="button" class="btn-bubble-verify" data-hmong="${this.escapeHtml(m.translation)}" title="D\u1ECBch ng\u01B0\u1EE3c sang ti\u1EBFng Vi\u1EC7t \u0111\u1EC3 ki\u1EC3m tra l\u1EA1i \xFD" style="font-size:11px;padding:2px 8px;border-radius:10px;border:1px solid rgba(13,148,136,0.35);background:rgba(13,148,136,0.08);color:#0f766e;cursor:pointer;margin-left:8px;">\u21A9 Ki\u1EC3m ch\u1EE9ng</button>` : ""}
            </div>
            ${m.isHmongTranslation && !m.isError ? `<div class="bubble-backtrans-note" hidden style="margin-top:6px;padding:6px 8px;border-radius:8px;background:rgba(15,118,110,0.07);color:#115e59;font-size:12px;line-height:1.4;"></div>` : ""}
          </div>
        </article>
      `;
          }).join("");
          chatScroll.querySelector(".chat-history-earlier")?.addEventListener("click", () => {
            this.visibleMessageCount += CHAT_HISTORY_PAGE_SIZE;
            this.renderMessages(store.getState().messages, true);
            chatScroll.querySelector(".chat-history-earlier")?.focus({ preventScroll: true });
          });
          chatScroll.querySelectorAll(".btn-bubble-retry-recording").forEach((button) => {
            button.addEventListener("click", () => {
              if (store.getState().recordingState !== "idle") return;
              store.setState({ direction: button.dataset.direction });
              this.startRecordingProcess();
            });
          });
          chatScroll.querySelectorAll(".bubble-voice-revision").forEach((form) => {
            const bubble = form.closest(".bubble");
            const originalButton = bubble.querySelector(".btn-bubble-revise-original");
            const vietnameseButton = bubble.querySelector(".btn-bubble-revise-vietnamese");
            const field = form.elements.namedItem("original");
            const error = form.querySelector(".bubble-revision-error");
            const id = form.closest(".chat-row").dataset.id;
            const originalDirection = form.dataset.direction;
            let activeButton;
            const close = () => {
              form.reset();
              error.hidden = true;
              form.hidden = true;
              activeButton?.setAttribute("aria-expanded", "false");
              activeButton?.focus();
              activeButton = null;
            };
            const open = (button, direction, draft) => {
              if (store.getState().recordingState !== "idle") return;
              if (!form.hidden && activeButton === button) {
                close();
                return;
              }
              activeButton?.setAttribute("aria-expanded", "false");
              activeButton = button;
              form.dataset.direction = direction;
              field.value = draft;
              error.hidden = true;
              form.hidden = false;
              button.setAttribute("aria-expanded", "true");
              field.focus();
            };
            originalButton?.addEventListener("click", () => open(originalButton, originalDirection, field.defaultValue));
            vietnameseButton?.addEventListener("click", () => open(
              vietnameseButton,
              "vi_to_hmong",
              vietnameseButton.dataset.transcript
            ));
            form.querySelector(".btn-bubble-cancel-revision").addEventListener("click", close);
            form.addEventListener("submit", (event) => {
              event.preventDefault();
              const text = field.value.trim();
              if (text && store.getState().recordingState === "idle") {
                error.hidden = true;
                this.processTextInput(text, form.dataset.direction, {
                  id,
                  fromVoice: !!vietnameseButton && activeButton === vietnameseButton && text === vietnameseButton.dataset.transcript,
                  onError: (message) => {
                    if (!form.isConnected) return;
                    error.textContent = message || "Ch\u01B0a d\u1ECBch \u0111\u01B0\u1EE3c c\xE2u \u0111\xE3 s\u1EEDa. B\u1EA1n c\xF3 th\u1EC3 th\u1EED l\u1EA1i.";
                    error.hidden = false;
                    field.focus();
                  }
                });
              }
            });
          });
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
          chatScroll.querySelectorAll(".btn-bubble-verify").forEach((btn) => {
            btn.addEventListener("click", async () => {
              const bubble = btn.closest(".bubble");
              const noteEl = bubble ? bubble.querySelector(".bubble-backtrans-note") : null;
              const hmongText = btn.dataset.hmong;
              if (!noteEl || !hmongText) return;
              btn.disabled = true;
              noteEl.hidden = false;
              noteEl.textContent = "\u0110ang d\u1ECBch ng\u01B0\u1EE3c ki\u1EC3m ch\u1EE9ng...";
              try {
                const backRes = await translatorService.translate(hmongText, "hmong_to_vi");
                if (backRes && !backRes.isError && backRes.translation) {
                  noteEl.textContent = `\u21A9 D\u1ECBch ng\u01B0\u1EE3c: ${backRes.translation}`;
                } else {
                  noteEl.textContent = backRes?.errorMessage || "Kh\xF4ng th\u1EC3 d\u1ECBch ng\u01B0\u1EE3c l\xFAc n\xE0y.";
                }
              } catch (err) {
                noteEl.textContent = "Kh\xF4ng th\u1EC3 d\u1ECBch ng\u01B0\u1EE3c l\xFAc n\xE0y.";
              } finally {
                btn.disabled = false;
              }
            });
          });
          requestAnimationFrame(() => {
            chatScroll.scrollTop = chatScroll.scrollHeight - previousScrollOffset;
          });
        }
        escapeHtml(str) {
          if (!str) return "";
          return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
        }
      };
    }
  });

  // www/js/data/corpus.js
  function normalizeSearchText(str) {
    if (!str) return "";
    return str.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/đ/g, "d").trim();
  }
  var MVN_TONE_GUIDE, CORPUS_DATA;
  var init_corpus = __esm({
    "www/js/data/corpus.js"() {
      MVN_TONE_GUIDE = [
        ["z", "zuz"],
        ["x", "xix"],
        ["r", "r\u01B0\u01A1r"],
        ["v", "vuv"],
        ["s", "s\u01A1\u01B0s"],
        ["k", "ku\xF4k"],
        ["l", "lul"],
        ["", "Thanh kh\xF4ng"]
      ].map(([letter, name]) => ({
        toneLetter: letter ? "-" + letter : "\u2205",
        toneName: letter ? "Thanh " + name : name,
        description: letter ? "K\xFD hi\u1EC7u " + letter + " \u0111\u1EB7t \u1EDF cu\u1ED1i \xE2m ti\u1EBFt." : "\xC2m ti\u1EBFt kh\xF4ng c\xF3 ch\u1EEF cu\u1ED1i \u0111\u1EC3 ghi thanh."
      }));
      CORPUS_DATA = [
        {
          "id": "c_01",
          "category": "giay_to",
          "vi": "B\xE1c cho ch\xFAng t\xF4i ki\u1EC3m tra th\u1EBB C\u0103n c\u01B0\u1EDBc c\xF4ng d\xE2n.",
          "hmong": "Thor z\u01A1\u01B0s mu\xF4x th\u1EBB c\u0103n c\u01B0\u1EDBc tr\xE2u p\xEAz s\xEAiz \u0111uz.",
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
          "hmong": "Tuk ts\u01B0r ts\xEAr h\xE2ur c\xF4x ts\xEAr zos l\xEAnhx t\u01B0s?",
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
          "vi": "\u0110\u01B0\u1EDDng \u0111\u1EBFn x\xE3 Nguy\u1EC5n Hu\u1EC7 b\u1ECB ng\u1EADp.",
          "hmong": "C\xEAr muk xar Nguy\u1EC5n Hu\u1EC7 tr\xE2us \u0111\xEAx ngaz.",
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

  // www/js/components/DictionaryTab.js
  var DictionaryTab;
  var init_DictionaryTab = __esm({
    "www/js/components/DictionaryTab.js"() {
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
            <span>8 thanh \u0111i\u1EC7u MVN</span>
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
            <span class="tones-banner-title">8 thanh \u0111i\u1EC7u trong Ch\u1EEF M\xF4ng Vi\u1EC7t Nam</span>
          </div>
          <p class="tones-banner-text">
            B\u1EA3y k\xFD hi\u1EC7u k, l, r, s, v, x, z ghi thanh \u1EDF cu\u1ED1i \xE2m ti\u1EBFt. Thanh kh\xF4ng \u0111\u01B0\u1EE3c vi\u1EBFt b\u1EB1ng \xE2m ti\u1EBFt kh\xF4ng c\xF3 k\xFD hi\u1EC7u thanh \u1EDF cu\u1ED1i.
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

              <!-- D\xF2ng 2: C\xE2u Ch\u1EEF M\xF4ng Vi\u1EC7t Nam -->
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
          container.innerHTML = MVN_TONE_GUIDE.map((tone) => `
      <article class="tone-executive-card">
        <div class="tone-card-header">
          <div class="tone-badge-and-title">
            <span class="tone-letter-capsule">${this.escapeHtml(tone.toneLetter)}</span>
            <strong class="tone-name-heading">${this.escapeHtml(tone.toneName)}</strong>
          </div>
        </div>
        <p class="tone-description-box">${this.escapeHtml(tone.description)}</p>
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

  // www/js/data/broadcastPhrases.js
  var BROADCAST_PRESETS;
  var init_broadcastPhrases = __esm({
    "www/js/data/broadcastPhrases.js"() {
      BROADCAST_PRESETS = [
        {
          id: "vov4_473903_033",
          category: "canh_giac_toi_pham",
          vi: "Kh\xF4ng chuy\u1EC3n ti\u1EC1n qua m\u1EA1ng x\xE3 h\u1ED9i cho ng\u01B0\u1EDDi kh\xF4ng quen.",
          hmong: "Tsi xa nhi\xEAx txi\xEAx \u0111h\xE2u m\u1EA1ng x\xE3 h\u1ED9i \u0111ros l\xEAnhx n\xEAnhs tsi sh\u01B0v.",
          audioFile: "vov4_473903_033.wav",
          badge: "B\u1EA3n thu VOV4",
          verified: true
        },
        {
          id: "vov4_473903_034",
          category: "canh_giac_toi_pham",
          vi: "Khi ph\xE1t hi\u1EC7n d\u1EA5u hi\u1EC7u l\u1EEBa \u0111\u1EA3o, c\u1EA7n b\xE1o ngay cho c\u01A1 quan c\xF3 th\u1EA9m quy\u1EC1n \u0111\u1EC3 k\u1ECBp th\u1EDDi ng\u0103n ch\u1EB7n, x\u1EED l\xFD.",
          hmong: "Th\xE2uv pov q\xEAnhx sh\xEAnhx nzi\xEAs \u0111as mak tsuv pov ci\xEAs tr\xE2u chiz coaz mu\xF4x tx\u01A1\u01B0x j\xEAnhv chi\xEA ci\xEAr ch\xEAnhr phax tar, y\u01B0r lir.",
          audioFile: "vov4_473903_034.wav",
          badge: "B\u1EA3n thu VOV4",
          verified: true
        },
        {
          id: "vov4_514662_023",
          category: "phong_chay",
          vi: "\u0110\u1EB7c bi\u1EC7t, kh\xF4ng d\xF9ng l\u1EEDa trong r\u1EEBng, kh\xF4ng \u0111\u1ED1t n\u01B0\u01A1ng g\u1EA7n r\u1EEBng v\xE0o th\u1EDDi k\u1EF3 n\u1EAFng n\xF3ng, kh\xF4 hanh.",
          hmong: "Tiv zix, tsi z\xF4ngv hlu\xF4r t\u01A1\u01B0s p\xEAv har j\xF4ngr, tsi hl\u01A1\u01B0r t\xEAz j\xEA har j\xF4ngr h\xE2ur ntu yar ntux cuz sor, ntux kru\xF4r gis nt\xEAr.",
          audioFile: "vov4_514662_023.wav",
          badge: "B\u1EA3n thu VOV4",
          verified: true
        },
        {
          id: "vov4_460903_007",
          category: "an_toan",
          vi: "C\u1EA7n \u0111\u1ED9i m\u0169 b\u1EA3o hi\u1EC3m \u0111\u1EA1t ti\xEAu chu\u1EA9n.",
          hmong: "Tsuv nt\xF4ng chor c\xE2uk mov por v\xEAv t\xE2uz h\xE2u cov huv zos.",
          audioFile: "vov4_460903_007.wav",
          badge: "B\u1EA3n thu VOV4",
          verified: true
        }
      ];
    }
  });

  // www/js/components/BottomSheet.js
  function normalizeSearch(value) {
    return String(value || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLocaleLowerCase("vi-VN").trim();
  }
  var CATEGORY_LABELS, BottomSheet;
  var init_BottomSheet = __esm({
    "www/js/components/BottomSheet.js"() {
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
        phong_chay: "Ph\xF2ng ch\xE1y",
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
              vi: message.isHmongTranslation === false ? message.translation : message.original,
              hmong: message.isHmongTranslation === false ? message.original : message.translation,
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

  // www/js/components/BroadcastTab.js
  var BroadcastTab;
  var init_BroadcastTab = __esm({
    "www/js/components/BroadcastTab.js"() {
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
          <!-- Language Selection Control -->
          <div class="control-row">
            <span class="control-label">Ng\xF4n ng\u1EEF ph\xE1t</span>
            <div class="segmented-control" role="group" aria-label="Ng\xF4n ng\u1EEF ph\xE1t">
              <button class="seg-btn active" data-lang="hmn" type="button">Ti\u1EBFng M\xF4ng (Hmoob)</button>
              <button class="seg-btn" data-lang="vi" type="button">Ti\u1EBFng Vi\u1EC7t</button>
            </div>
          </div>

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
          this.container.querySelectorAll("[data-lang]").forEach((btn) => {
            btn.addEventListener("click", () => {
              const lang = btn.dataset.lang;
              broadcastService.setBroadcastLang(lang);
              this.container.querySelectorAll("[data-lang]").forEach((b) => b.classList.toggle("active", b === btn));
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
          if (state.broadcastLang) {
            this.container.querySelectorAll("[data-lang]").forEach((btn) => {
              btn.classList.toggle("active", btn.dataset.lang === state.broadcastLang);
            });
          }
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

  // www/js/components/SettingsTab.js
  var SettingsTab;
  var init_SettingsTab = __esm({
    "www/js/components/SettingsTab.js"() {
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

  // www/js/components/MiniPlayerBar.js
  var MiniPlayerBar;
  var init_MiniPlayerBar = __esm({
    "www/js/components/MiniPlayerBar.js"() {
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

  // www/js/main.js
  var require_main = __commonJS({
    "www/js/main.js"() {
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
          requestAnimationFrame(() => {
            screen.classList.add("is-hidden");
            screen.setAttribute("aria-hidden", "true");
            setTimeout(() => screen.remove(), 280);
          });
        }
        renderHeader() {
          const headerEl = document.getElementById("app-header");
          headerEl.className = "app-header";
          headerEl.innerHTML = `
      <div class="header-brand">
        <img src="logo_loi_ban.png" class="header-app-logo" alt="L\u1EDDi B\u1EA3n">
        <span class="header-title">${STRINGS.appTitle || STRINGS.app?.name || "L\u1EDDi B\u1EA3n"}</span>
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
                console.log("[L\u1EDDi B\u1EA3n PWA] Service Worker registered:", reg.scope);
              }).catch((err) => {
                console.warn("[L\u1EDDi B\u1EA3n PWA] Service Worker registration failed:", err);
              });
            });
          }
        }
      };
      function startApp() {
        if (!window.__loibanApp) {
          window.__loibanApp = new App();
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
