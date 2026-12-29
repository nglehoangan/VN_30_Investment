# VCB và 24 mã tiếp theo · 30/11/2026

VCB giữ 42/100 nghiên cứu, độ phủ 100%. [Phiên bản BANK đã duyệt](VCB_BANK_VERSION_APPROVED.json) và [kiểm tra cách ly](VCB_BANK_APPROVAL_CHECK.json) thay thế trạng thái chờ duyệt BANK trong [hướng dẫn](HANDOFF_20261229.md). Không cần duyệt lại BANK hoặc SG-01. Chưa có admission production, binding S4 và consumer. Dùng ngày biết thực tế khi nhập. Không cấp AS_KNOWN.

## Phân tích sơ bộ

Các cột tăng trưởng là % thay đổi lợi nhuận sau thuế so với cùng kỳ trên cùng chuỗi API, với mẫu số dương. Dấu ✓ chỉ hash tài liệu FY2025 khớp giữa manifest và bản trích. Cột cuối là tỷ lệ số thô API/PDF trước điều chỉnh đơn vị, không tự động quy đổi. Dấu — là thiếu đối chiếu. Xem từng mã để truy xuất số liệu và phép tính. Trong tệp, E/A là vốn chủ trên tài sản sau đối chiếu cân đối, G/R là biên gộp, NI/R là biên ròng và CFO/NI là dòng tiền kinh doanh trên lợi nhuận. Bản trích chưa được xác nhận toàn bộ. Không dùng số quý để thay thế năm.

| Mã | Ngành | Hash | FY25 | Q1/26 | Q2/26 | Q3/26 | API/PDF FY25 |
|---|---|---|---:|---:|---:|---:|---:|
| [HPG](annual-research/HPG.json) | MATERIALS | ✓ | 29.076 | 170.342 | 50.649 | — | — |
| [BID](annual-research/BID.json) | BANK | ✓ | 18.849 | 15.508 | 20.203 | — | 1000000.00000000 |
| [BSR](annual-research/BSR.json) | ENERGY | ✓ | 782.596 | 1969.225 | 780.968 | — | — |
| [CTG](annual-research/CTG.json) | BANK | ✓ | 36.844 | 62.928 | 20.831 | — | 1000000.00000000 |
| [GAS](annual-research/GAS.json) | UTILITIES | ✓ | 9.268 | 8.373 | 25.221 | — | — |
| [GVR](annual-research/GVR.json) | MATERIALS | ✓ | 24.280 | 85.383 | 67.780 | — | 1.00000000 |
| [HDB](annual-research/HDB.json) | BANK | ✓ | 28.880 | 12.494 | 57.721 | — | 1000000.00000000 |
| [LPB](annual-research/LPB.json) | BANK | — | 17.503 | -10.052 | 5.209 | — | — |
| [MCH](annual-research/MCH.json) | RETAIL | ✓ | -14.600 | 11.521 | 10.165 | — | 1.00000000 |
| [MSN](annual-research/MSN.json) | RETAIL | ✓ | 58.308 | 100.763 | 134.652 | — | — |
| [MWG](annual-research/MWG.json) | RETAIL | — | 89.448 | 78.156 | 102.404 | — | — |
| [SAB](annual-research/SAB.json) | RETAIL | ✓ | 1.743 | 55.752 | -0.588 | — | — |
| [SHB](annual-research/SHB.json) | BANK | ✓ | 28.303 | 6.567 | -1.245 | — | 1000000.00000000 |
| [SSB](annual-research/SSB.json) | BANK | ✓ | 14.400 | -68.199 | -17.846 | — | 1000000.00000000 |
| [SSI](annual-research/SSI.json) | SECURITIES | — | 44.349 | 51.375 | 27.313 | — | — |
| [STB](annual-research/STB.json) | BANK | ✓ | -41.124 | -45.303 | -53.460 | — | 1000000.00000000 |
| [TCX](annual-research/TCX.json) | SECURITIES | — | 47.631 | 13.554 | 19.141 | — | — |
| [VHM](annual-research/VHM.json) | REAL_ESTATE | — | 23.557 | 866.253 | 217.035 | — | — |
| [VIB](annual-research/VIB.json) | BANK | ✓ | 1.124 | 15.736 | -8.237 | — | 1000000.00000000 |
| [VIC](annual-research/VIC.json) | REAL_ESTATE | — | 109.717 | 150.116 | 551.707 | — | — |
| [VJC](annual-research/VJC.json) | INDUSTRIAL | ✓ | 51.241 | 59.573 | -46.529 | — | — |
| [VPB](annual-research/VPB.json) | BANK | ✓ | 52.342 | 60.852 | 77.740 | 20.359 | 1000000.00000000 |
| [VPL](annual-research/VPL.json) | REAL_ESTATE | ✓ | -56.797 | 1568.522 | 279.029 | — | — |
| [VRE](annual-research/VRE.json) | REAL_ESTATE | ✓ | 57.380 | 36.424 | 30.429 | — | 1000000.00000000 |

FR02 cần ngày công bố thực tế gắn đúng bản báo cáo. Nhãn kiểm toán và thời gian tải không xác lập ngày này. Chưa đủ căn cứ khóa T1, kế thừa, chấm 23 tiêu chí hoặc trình duyệt. OPEN là chưa chấm. Không dùng các biến động một năm để suy ra tăng trưởng bền vững, hiệu quả tái đầu tư hoặc mức an toàn vốn.

[Checkpoint hệ thống](QUEUE_RESULTS.json) giữ các ràng buộc WR01, SG-01 cho ngân hàng, adapter cho các ngành khác, chỉ mục công bố, khoảng thu thập và chuẩn hóa riêng CTG. Những giới hạn vận hành không loại bỏ phương pháp phân tích ngành.
