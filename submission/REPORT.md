# Báo cáo & Phiếu phát hành v2 · Lab Day 28 (Buổi 13)

- **MSHV:** 2A202604111
- **Họ và tên:** Phạm Ngọc Long
- **Lớp (L3/L4):** L3

## 1. Dự đoán

Điền 5 dự đoán **trước khi** chạy `python run.py all` (kiểm tra bằng `python run.py check CP0`):

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Bộ nhận thức `det-v2` có độ trễ trung bình ~27 ms (nhỏ hơn ngân sách 33,3 ms ở 30 Hz). Khi phát lại theo thời gian thực trên cảnh đông người, tỷ lệ rớt khung có bằng 0 % không? | Không, vì 27 ms chỉ là độ trễ trung bình; ở cảnh đông người vẫn có những khung vượt quá 33,3 ms bị che khuất bởi trung bình và bởi cách chạy liên tiếp không kiểm tra hạn chót 33,3 ms của từng khung |
| 2 | Planner `EgoMLP` chỉ đọc lịch sử tốc độ 1,5 s qua của chính robot (không nhìn vật cản) sẽ xếp hạng cao hay thấp trên sai số L2 vòng hở? Và chuyện gì xảy ra khi cho tự cầm lái vòng kín? | Planner chỉ học trạng thái ego thì chắc chắn sẽ xếp hạng cao (sai số L2 thấp) cho kiểm tra vòng hở vì vòng hở chỉ đo độ khớp quỹ đạo so với nhật ký đã ghi. Khi được cầm lái trong vòng kín (closed-loop) thì khả năng rất cao sẽ xảy ra va chạm và đạt điểm cực thấp. |
| 3 | Nếu giữ nguyên chuyển động đã ghi của xe bám đuôi trong log (phát lại không phản ứng), planner an toàn phanh sớm trước người đi bộ sẽ gặp hiện tượng gì? | Xe bám đuôi không phản ứng (chạy theo quỹ đạo cũ trong log lúc người lái chưa phanh sớm) sẽ không giảm tốc kịp khi planner an toàn phanh sớm trước người đi bộ, dẫn đến va chạm đuôi giả (false rear-end collision) và làm bài kiểm tra phát lại cứng đánh giá sai / loại nhầm cả planner an toàn. |
| 4 | Chạy thử 30 lượt đêm mưa không xảy ra va chạm nào (`0/30`): có đủ bằng chứng kết luận xác suất va chạm dưới 1 % ở mức tin cậy 95 % không? | Không, ngay cả với 0/30 lượt bị va chạm ở mức tin cậy 95%, theo quy tắc 3/N, cận trên xác suất va chạm vẫn lên tới ~9.5-10% (rất xa so với ngưỡng <1%). Cần ít nhất khoảng 300 lượt không lỗi mới có thể coi là đủ bằng chứng |
| 5 | Khi huấn luyện bù dữ liệu vòng kín bằng thuật toán DAgger (`PercMLP_plus`), sai số L2 vòng hở so với nhật ký người lái sẽ giảm (tốt hơn) hay tăng (kém hơn) so với `PercMLP`? | PercMLP mới chỉ học theo log của người lái giỏi, nên L2 đang tối ưu, tuy nhiên gặp ca lạ trong vòng kín thì lúng túng, đánh giá không được tốt. Nếu huấn luyện cải thiện với thuật toán DAgger, sai số L2 khả năng cao sẽ tăng (không còn khớp với hành vi của người lái giỏi) nhưng bù lại đánh giá trong vòng kín sẽ tốt hơn. |

## 2. Phát lại nhật ký và kiểm toán lát cắt (CP1 · Chặng 1 của Phiếu phát hành)

- Trường còn thiếu trong thẻ kê khai lỗi (`incomplete_manifest`): `calib_id` — hậu quả nếu thiếu trường này: không xác định được bộ tham số hiệu chuẩn cảm biến/camera đã dùng, khiến việc phát lại nhật ký sai lệch tọa độ hoặc không tái lập được kết quả.
- Độ trễ trung bình của `det-v2` = `27,06` ms (`27.059012` ms), nhưng tỷ lệ rớt khung thời gian thực `v2_frame_drop_rate` = `0,14` (`14 %`).
- Lát cắt bị suy giảm trên `det-v2`: `day_occluded` (mức thay đổi Recall = `-0,059`, tụt 5,9 điểm % so với `det-v1`).

## 3. Vòng hở so với Vòng kín (CP2 · Chặng 2)

- Hạng 1 vòng hở (L2 thấp nhất): `EgoMLP` (`ADE` = `0,033119` m) · Hạng 1 vòng kín: `PercMLP_plus` (`score` = `1,0000`).
- Hệ số tương quan hạng Spearman `spearman_goodness_corr` = `-0,2`. Giải thích cơ chế shortcut của `EgoMLP` và lệch phân phối trạng thái (*covariate shift*) của `PercMLP` (đối chiếu `results/fig_cp2_open_vs_closed.png`): `EgoMLP` tận dụng lối tắt từ lịch sử tốc độ 1,5 s của chính ego (tương quan mạnh với quán tính trong log) nên đạt `ADE = 0,033119` m (hạng 1 vòng hở), nhưng do mù với vật cản nên khi chạy vòng kín bị va chạm `8,33 %` (`score = 0,776709`, tụt xuống hạng 3). Ngược lại, `PercMLP` chỉ học theo trạng thái đẹp trong log người lái; khi tự lái vòng kín, sai số nhỏ tích tụ đẩy xe vào trạng thái lạ ngoài phân phối (*covariate shift*) dẫn đến phanh trễ và va chạm `16,67 %` (`score = 0,67`, hạng 4).

## 4. Kịch bản và Tác nhân phản ứng (CP3 · Chặng 4–5)

- Số va chạm đuôi giả được loại bỏ khi chuyển từ `replay` sang `reactive`: `60` lượt (từ `60` xuống `0`).
- Độ bao phủ miền vận hành của 90 đoạn log tự nhiên: `9` / 20 ô (`coverage_ratio` = `0,45`).
- Tỷ lệ ô va chạm trên lưới cắt ngang 30 biến thể: `PercMLP` = `1,0` (`100 %`) so với `PercMLP_plus` = `0,0` (`0 %`) (`results/fig_cp3_cutin_grid.png`).

## 5. Thống kê Wilson, Oracle Substitution và Cổng phát hành (CP4–CP5 · Chặng 3, 6 và 7)

- Khoảng tin cậy Wilson 95 % trên 60 kịch bản ghép cặp: `v1` = `[0,7389, 0,9190]`, `v2_monolith` = `[0,3773, 0,6227]`, `v2_staged_patch` = `[0,9114, 0,9971]`; khoảng **Scene-Cluster Bootstrap 95 %** của `v2_staged_patch` = `[0,95, 1,0]`; số cặp bất đồng (`discordant_pairs`) = `10` (`v2_only = 9`, `v1_only = 1`).
- Cận trên xác suất va chạm khi 0/30 lượt lỗi (`rule_of_three_upper_bound`) = `0,095034` (~`9,50 %`).
- Kết quả **Oracle Substitution** trên dữ liệu MSHV của bạn: nút thắt số 1 là khối `perception` (mức tăng thành công +`0,3667`, tức +36,7 điểm %; trong khi `planner` +`0,10` và `delay` `-0,0167`).
- Tham số **lá chắn an toàn (`tune_safety_shield`)** bọc `PercMLP`: `shield_ttc_s` = `1,1` s, `shield_brake` = `1,6` m/s² → tỷ lệ va chạm trên 36 kịch bản kiểm tra tách riêng (*held-out*) giảm xuống `0,0` (điểm vòng kín = `1,0`).
- **Quyết định cuối cùng của Cổng phát hành 6 quy tắc (`results/release_sheet.json`):**
  - `v2_monolith`: quyết định = `ROLLBACK`, các quy tắc bị chặn = `R2_realtime_latency, R3_slice_non_regression, R4_closed_loop_wilson, R5_scenario_grid_safety, R6_latency_robustness` (và vượt ngưỡng rollback `reactive_grid_crash_rate = 1,0 > 0,4`).
  - `v2_dagger_only`: quyết định = `HOLD`, các quy tắc bị chặn = `R2_realtime_latency, R3_slice_non_regression, R4_closed_loop_wilson, R6_latency_robustness`.
  - `v2_staged_patch`: quyết định = `PROMOTE`, các quy tắc bị chặn = `không có (đạt cả 6/6 quy tắc)`.
  - Phương án được chọn triển khai `selected_candidate` = `v2_staged_patch` (`action` = `PROMOTE`).
- Đường cong `latency_stress_curve` trong `results/cp5_release_gate.json` (thành công của `v1`, `v2` chưa vá và `v2` đã vá ở `0 / 100 / 200 ms`) bạn đo được là: `v1 = [0,85, 0,85, 0,85]`, `v2_unpatched_det = [0,60, 0,60, 0,60]`, `v2_patched = [0,9833, 0,9833, 0,9833]` (`v2_unpatched_drop_0_to_200ms = 0,0`). Đường cong này phẳng hay có tụt, và vì sao (gợi ý: so với độ trễ nhận diện và việc bỏ sót vật cản)? Đường cong phẳng vì trong hành lang mô phỏng này độ trễ thêm `200 ms` vẫn nằm trong biên phanh an toàn; mức thành công thấp của `v2` chưa vá (`0,60`) là do bỏ sót vật cản ở lát cắt `day_occluded`, không phải do trễ truyền lệnh. Quy tắc `R6` đạt có đủ để kết luận hệ thống chịu được độ trễ lớn hơn không? Không — chỉ chứng minh hệ thống không tụt trong dải `0–200 ms` của mô phỏng hiện tại, không thể suy diễn cho độ trễ lớn hơn `200 ms` hay các tình huống khoảng hở hẹp / tốc độ cao hơn.
- Bốn lỗi cài sẵn `B1`, `B2`, `B3`, `B4` đã sửa ở đâu và nếu để sót sẽ làm sai lệch phiếu phát hành thế nào? `B1` (`realtime_drop_rate`, `starter/replay.py`) gộp trung bình trước khi so `33,3 ms` làm tỷ lệ rớt khung `14 %` biến thành `0 %` (lọt `R2`); `B2` (`closed_loop_score`, `starter/open_vs_closed.py`) chỉ trừ `0,25` thay vì nhân `0` khi va chạm làm thổi phồng điểm vòng kín của planner gây tai nạn; `B3` (`rule_of_three_upper_bound`, `starter/diagnosis.py`) trả về `0,0` khi `0/30` lỗi tạo cảm giác an toàn giả thay vì cận trên `9,50 %`; `B4` (`stress_degradation_drop`, `starter/release_gate.py`) tính ngược dấu `success_200ms - success_0ms` làm sai chiều suy giảm khi chịu áp lực độ trễ.

## 6. Đối chiếu dự đoán, giải thích và lộ trình khắc phục

- Đối chiếu 5 dự đoán ở mục 1 với kết quả sau khi chạy `python run.py all` (dự đoán nào đúng, nào lệch, và vì sao, dựa trên số đo từ dữ liệu `MSHV` của bạn): Các dự đoán 1–4 đều khớp: (1) `det-v2` có trễ trung bình `27,06 ms` nhưng rớt `14 %` khung thời gian thực; (2) `EgoMLP` xếp hạng 1 vòng hở (`ADE = 0,033119 m`) nhưng tụt hạng vòng kín (`score = 0,776709`, va chạm `8,33 %`, Spearman `-0,2`); (3) phát lại cứng tạo `60/60` va chạm đuôi giả trên `SafeRule` và mất hết khi dùng `reactive`; (4) `0/30` lỗi chỉ cho cận trên `9,50 % > 1 %`. Riêng dự đoán 5 có một điểm lệch thú vị trên số đo MSHV: `PercMLP_plus` đứng đầu vòng kín (`score = 1,0`, `0 %` va chạm so với `16,67 %` của `PercMLP`), nhưng `ADE` vòng hở của `PercMLP_plus` (`0,517528 m`) thực tế lại thấp hơn `PercMLP` (`0,813165 m`) dù vẫn cao hơn nhiều so với `EgoMLP` (`0,033119 m`).
- Giải thích vì sao phát lại cứng (`replay`) có thể loại nhầm cả planner an toàn, và giới hạn lực phanh của `PercMLP` ảnh hưởng thế nào đến kết quả: Phát lại cứng giữ nguyên quỹ đạo xe sau đã ghi trong log lúc người lái cũ chưa phanh sớm, nên khi planner an toàn phanh sớm trước người đi bộ thì xe sau đâm vào đuôi gây `60` va chạm đuôi giả. Còn `PercMLP` bị trần phanh yếu nên trên lưới cắt ngang sát (`reactive`) bị va chạm `100 %` (`1,0`), chỉ giảm về `0 %` khi bọc lá chắn an toàn (`ttc = 1,1 s`, `brake = 1,6 m/s²`) hoặc dùng `PercMLP_plus`.
- Giải thích vì sao 90 đoạn log tự nhiên chỉ phủ chưa tới nửa miền vận hành, và ý nghĩa của số cặp bất đồng (`discordant_pairs`): Log tự nhiên tập trung vào các trạng thái lái bình thường nên chỉ phủ `9/20` ô (`45 %`), bỏ trống `11` ô biên nguy hiểm; `10` cặp bất đồng (`v2_only = 9`, `v1_only = 1`) là 10 kịch bản cho thấy sự khác biệt thực sự giữa `v2_staged_patch` và `v1` (cải thiện ròng `+13,33 %`), cần mở log xem trực tiếp từng cặp để kiểm tra ca thoái lui `v1_only = 1`.
- Lộ trình khắc phục đề xuất trước lần phát hành tiếp theo (cần thu thêm dữ liệu lát cắt nào, chạy thử song song ở chế độ bóng *shadow mode* ra sao, và khi nào mới cần lo về độ trễ truyền lệnh): Thu thập thêm dữ liệu ở lát cắt `day_occluded` và `11` ô biên còn trống của miền vận hành; triển khai `v2_staged_patch` ở chế độ bóng (*shadow mode*) song song với `v1` trên xe thực để đối chiếu quyết định trước khi giao quyền điều khiển hoàn toàn; chỉ cần lo lắng sâu hơn về độ trễ truyền lệnh khi vận hành ở tốc độ cao hơn, khoảng hở cắt ngang hẹp hơn hoặc khi trễ hệ thống vượt quá ngưỡng `200 ms` khỏi biên an toàn hiện tại.
