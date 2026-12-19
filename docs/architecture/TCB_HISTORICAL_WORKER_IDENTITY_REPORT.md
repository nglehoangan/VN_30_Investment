# TCB · Danh tính worker ngày 22/11/2026

**VERIFIED_HISTORICAL_WORKER** · Phase A · 15/12/2026 · agent-architecture-migration

Hai patch đã ghim tái lập độc lập cùng 11.295 byte, 200 dòng cho `tools/scoring/vn30_score_worker.mjs`. SHA-256 đầy đủ là `09d1e5376a2e70850686aaa3f567d4aac557610e02c1e218f10505d338de8886`. Kiểm kê trước bỏ sót nguồn khôi phục dạng patch.

## Danh tính lịch sử

- TCB · HOSE · BANK · cutoff kinh tế **30/10/2026**. Ngày 22/11 là ngày hồ sơ và phê duyệt. Profile `TCB_OFFICIAL_LIMITED_V1`, contract `current-scoring-executable-authority-v2`, mục đích gốc `CURRENT_FORMAL_VALUATION`. Lượt này chỉ replay danh tính byte.
- Thư mục `docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e` mang mã `exec-c636021bde64b53de84eb66e`. Bốn hồ sơ không khai executionId hoặc receiptId riêng. [Route đăng ký](../../docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_SCORE_EXECUTION_REGISTERED_ROUTE.json) ghim bản B đã duyệt. [Biên nhận thực thi](../../docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_SCORE_EXECUTION_RESULT.json) ghi execution ID `exec-0b19b7fa3d5a2c4db8eb53f6`, queue `queue-fb22f89664c9ed6b1a867e46`, trạng thái lịch sử COMPLETED, SHA-256 tệp `822f6990d7b81d7ed946bd0a4bdb5f05b5253eead85b8f1cc733173d8a66ea55`. Không có trường receiptId riêng. Dùng đường dẫn và hash để nhận diện. Không gán lần chạy này cho bản A.
- Bản nền đối chiếu theo [báo cáo gốc](../../docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_FINAL_SCORING_AUTHORIZATION_REPORT.md) là `575265a98cf08448911a51971d24c9acd19a5637`, blob `e2d65726492b23afc86a70cd49a0c9ca362a9f53`, SHA-256 `49e6b49d4c953ea99c87d4a17c0822becf301691b2f759171ec2295cfdeb4489`. Commit lưu hai patch và bốn hồ sơ là `41b9bf2d6c13b6d85ca7f99c29d13412fcc523b6`. Không có bằng chứng commit riêng chứa worker sau áp patch.

## Bốn hồ sơ và biên nhận

A là phiên bản đầu, B là bản hiệu chỉnh. JSON Pointer là `/authority/code/26` trong đề xuất và `/code/26` trong hồ sơ đã duyệt. Cả 33 mục code, codeHash và approvalPayloadHash khớp theo từng cặp.

| Bản | Hồ sơ | Dòng path và SHA | SHA-256 tệp |
|---|---|---|---|
| B | [TCB_CORRECTED_RUNTIME_AUTHORITY_APPROVED.json](../../docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_CORRECTED_RUNTIME_AUTHORITY_APPROVED.json) | 117–118 | 01d34a843c110b939ed276bc9231a2ec36ff3a82a3375e2282fa38a8fbc1cecf |
| A | [TCB_LIMITED_SCORING_RUNTIME_AUTHORITY_APPROVED.json](../../docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_LIMITED_SCORING_RUNTIME_AUTHORITY_APPROVED.json) | 117–118 | 638ea65157aa33f2b02daf4db89fe9a625400314af24b6c0cc6973a077ee649e |
| B | [TCB_LIMITED_SCORING_RUNTIME_AUTHORITY_CORRECTED_PROPOSAL.json](../../docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_LIMITED_SCORING_RUNTIME_AUTHORITY_CORRECTED_PROPOSAL.json) | 131–132 | bf1b0bd7f97065a8ba01f3bdaa7b35391e4d6a630ef8df46ec2e8f947432359f |
| A | [TCB_LIMITED_SCORING_RUNTIME_AUTHORITY_PROPOSAL.json](../../docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_LIMITED_SCORING_RUNTIME_AUTHORITY_PROPOSAL.json) | 131–132 | 17cb8ba2e3d4f67e37d5d8671d411c69d06b88120d43562383f47602aac146ca |

- B · [TCB_CORRECTED_EXECUTABLE_OWNER_APPROVAL.json](../../docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_CORRECTED_EXECUTABLE_OWNER_APPROVAL.json) · SHA-256 `e82e5b3598b2f02a157fb590e642f9f3b257afea0a17618db5a0267b2787553e` · approvalPayloadHash `df2b56d63f381da9b4985ed568c381d3d757c7491cf0219125bb9ea2b0b30c21` · codeHash `8050ba02a664f45de0912ca2c015c3e0c21759e553ae8b6103553740e08f46f7`.
- A · [TCB_LIMITED_SCORING_EXECUTABLE_OWNER_APPROVAL.json](../../docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_LIMITED_SCORING_EXECUTABLE_OWNER_APPROVAL.json) · SHA-256 `4b113133ebdf06e1d903ae3f7b4792b8542e780551023f77ace9329a06c552da` · approvalPayloadHash `6a7be7ce88fb5ee01d39570bd6c7d32596965f370d27c56ee346b90a95c71ac2` · codeHash `c74608a8b05d194081b8e946ca3b891bac545f4ecbb12c5d72ef55123055d007`.

## Lịch sử Git và kho lưu trữ

`git log --all --full-history -- vn30_score_worker.mjs` không có kết quả tại gốc. Đã chạy lại với cả hai đường dẫn bên dưới. `git rev-list --all --objects | rg 'vn30_score_worker.mjs'` trả sáu blob. `git log --all -S'09d1e5376a2e7085' --oneline --all` tìm thấy commit hồ sơ 41b9bf2d. Đã so git show với git cat-file cho từng blob, giữ nguyên xuống dòng và so đủ 64 ký tự. Không có bản trực tiếp nào khớp. Kiểm tra 1.107 thành viên tệp trong 27 ZIP và 38 tệp gzip dưới docs, outputs, backups không phát hiện bản nguyên vẹn khớp.

| Commit thay đổi | Path | Git blob | Byte / dòng | SHA-256 |
|---|---|---|---|---|
| bbd00462ae69df0f9453b6140ca62d64baa2d31e | tools/scoring/vn30_score_worker.mjs | 853764bf419294174f41985e6805fc793c126ecb | 11176 / 198 | 573ddbea5b3946238a10817e8858b8c0c7e1dff0483732003e86ef26df3bbf4f |
| 1ddecfb82d1a57298ada12349ad54140db2ba98a | tools/scoring/vn30_score_worker.mjs | e2d65726492b23afc86a70cd49a0c9ca362a9f53 | 11050 / 197 | 49e6b49d4c953ea99c87d4a17c0822becf301691b2f759171ec2295cfdeb4489 |
| 6aa4cfda984d233cdc1b76304a96d5a63cd9eca9 | tools/scoring/vn30_score_worker.mjs | 6684a1a70d5dac83a4262eea0443dbb1fc4365cd | 10432 / 192 | 5e2015b649237daabfb9e184237f02ee2793a80426f2b16e5157625128386529 |
| f1fc30c17b8bbcf1cbdc1ac1aa11fa125da3fb8f | tools/scoring/vn30_score_worker.mjs | 4f4b9f13f5c2d77989cd55488f7a719bedeb46f6 | 8662 / 160 | 76d679c4437bb440caf3ddc8b3e18f4af13032ef048d47a63c2ac2a03c05df43 |
| 4ae373fec5950a258f0ade3b84c5ce25f4551755 | tools/scoring/vn30_score_worker.mjs | e62cceffc98401bb458fe8df33ae1ff2be473c24 | 8460 / 158 | c5505b98ee23c5cad77fb75db95915adc30092e7d4e232774e9f3810f0da73bc |
| 54ee0266cf19027f8281411cf8683aff71243181 | scripts/vn30_score_worker.mjs | 7e02f593b0c42ef31e2b172655784eccb4365a10 | 8450 / 158 | 26daa8e1064cd9bb421bbe16df4399394567d40323e944a7a56317e5d018771f |

## Replay danh tính · PASS

- [TCB_LIMITED_SCORING_RUNTIME_CORRECTED_CANDIDATE.patch](../../docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_LIMITED_SCORING_RUNTIME_CORRECTED_CANDIDATE.patch) · SHA-256 70cd9bf4650e91f858bd8e90cc7c96bbd00ffdaf26d1a75e083a794c8cf1140f
- [TCB_LIMITED_SCORING_RUNTIME_CANDIDATE.patch](../../docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e/TCB_LIMITED_SCORING_RUNTIME_CANDIDATE.patch) · SHA-256 dc7a730b5fb812662e542c3aac59761f7007d2ee836d04f18b6aa63624f55c01

Hai patch có phần worker ở dòng 103–121. Đã đối chiếu 12 dòng gốc 95–106, thay bằng 15 dòng 95–109 và giữ nguyên mọi byte khác. Chạy từ gốc repository để kiểm chứng trong bộ nhớ.

```sh
python3 -B - <<'PY'
from pathlib import Path
import hashlib,json,subprocess,zipfile,gzip,tarfile,io
D=Path('docs/fundamental-data-engine/tcb-scoring-readiness/2026-11-22/exec-c636021bde64b53de84eb66e')
A=Path('docs/architecture')
W='tools/scoring/vn30_score_worker.mjs'
H='09d1e5376a2e70850686aaa3f567d4aac557610e02c1e218f10505d338de8886'
B='575265a98cf08448911a51971d24c9acd19a5637'
C='41b9bf2d6c13b6d85ca7f99c29d13412fcc523b6'
def git(*a):return subprocess.check_output(['git',*a])
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):
 b=Path(p).read_bytes()
 assert b==git('show',C+':'+str(p)),p
 return b
def pin(x):
 b=read(x['path']);assert sha(b)==x['sha256'];return b
base=git('show',B+':'+W)
assert sha(base)=='49e6b49d4c953ea99c87d4a17c0822becf301691b2f759171ec2295cfdeb4489'
candidates=[]
for c in git('log','--all','--full-history','--format=%H','--',W,'scripts/vn30_score_worker.mjs').decode().splitlines():
 for line in git('ls-tree',c,W,'scripts/vn30_score_worker.mjs').decode().splitlines():
  mode,kind,oid,path=line.split();b=git('show',c+':'+path)
  assert b==git('cat-file','blob',oid) and sha(b)!=H
  candidates.append(f'| {c} | {path} | {oid} | {len(b)} / {len(b.splitlines())} | {sha(b)} |')
assert len(candidates)==6
rows=[];patches=[];results=[];receipts=[]
for f in sorted(D.glob('*RUNTIME_AUTHORITY*.json')):
 b=read(f);o=json.loads(b);a=o.get('authority',o)
 assert a['code'][26]=={'path':W,'sha256':H} and len(a['code'])==33
 assert a['purpose']=='CURRENT_FORMAL_VALUATION' and a['runtimeProfile']=='TCB_OFFICIAL_LIMITED_V1'
 corrected='CORRECTED' in f.name
 tag='B' if corrected else 'A'
 if 'patch' in o:
  ref=o['patch'];patches.append(ref);p=pin(ref).splitlines(True)
  assert p[102:105]==[s.encode()+b'\n' for s in ['--- a/'+W,'+++ b/'+W,'@@ -95,12 +95,15 @@']]
  assert p[121].startswith(b'--- a/') and sum(x==p[102] for x in p)==1
  h=p[105:121];lines=base.splitlines(True)
  assert [x[1:] for x in h if x[:1]!=b'+']==lines[94:106]
  new=[x[1:] for x in h if x[:1]!=b'-'];assert len(new)==15
  worker=b''.join(lines[:94]+new+lines[106:]);assert sha(worker)==H
  results.append(worker)
  approved=json.loads(read(D/('TCB_CORRECTED_RUNTIME_AUTHORITY_APPROVED.json' if corrected else 'TCB_LIMITED_SCORING_RUNTIME_AUTHORITY_APPROVED.json')))
  for k in ('code','codeHash','approvalPayloadHash'):assert a[k]==approved[k],k
  loc='131–132'
 else:
  ref=a['ownerApproval']['receipt'];receipt=json.loads(pin(ref));pin(receipt['source'])
  assert a['approvalPayloadHash'] in receipt['statement']
  receipts.append(f"- {tag} · [{Path(ref['path']).name}](../../{ref['path']}) · SHA-256 `{ref['sha256']}` · approvalPayloadHash `{a['approvalPayloadHash']}` · codeHash `{a['codeHash']}`.")
  loc='117–118'
 rows.append(f'| {tag} | [{f.name}](../../{f}) | {loc} | {sha(b)} |')
assert len(rows)==4 and len(results)==2 and results[0]==results[1]
route=json.loads(read(D/'TCB_SCORE_EXECUTION_REGISTERED_ROUTE.json'));pin(route['executable'])
assert route['executable']['path'].endswith('/TCB_CORRECTED_RUNTIME_AUTHORITY_APPROVED.json')
r=read(D/'TCB_SCORE_EXECUTION_RESULT.json');res=json.loads(r)
assert res['executionId']=='exec-0b19b7fa3d5a2c4db8eb53f6' and res['request']['referenceDate']==route['subject']['cutoff']=='2026-10-30' and res['ticker']==route['subject']['ticker']=='TCB'
assert res['evidence'][-1]['ownerApprovalHash']==json.loads(read(D/'TCB_SCORE_EXECUTION_OWNER_APPROVAL.json'))['approvalHash']

print(len(worker),sha(worker))
PY
```

## Phụ thuộc và bước tiếp theo

Đã xác minh hai patch, hai biên nhận phê duyệt và nguồn đi kèm, liên kết route B và biên nhận thực thi. Không còn thiếu dependency cho danh tính worker TCB này. Không chạy scoring hoặc kiểm chứng lại toàn bộ môi trường thực thi. Giữ cả hai patch, commit nền, hồ sơ và worker hiện hành. Khi cần replay, chạy lại lệnh trên trước khi dùng môi trường cô lập. Không cần Owner phê duyệt lại. Các pin khác của worker vẫn thuộc backlog riêng.

SHA-256 SQLite trước và sau kiểm tra là `f21dc38e9db7424ec39db51bb463de3d11cc60cd64fe4729321fbde323c40883`.
