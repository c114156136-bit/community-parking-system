"""獨立功能測試，使用暫存資料庫，不會修改正式資料。"""
from pathlib import Path
from tempfile import TemporaryDirectory
from parking_manager import ParkingManager


def main():
    with TemporaryDirectory() as folder:
        path = Path(folder) / 'test.db'
        m = ParkingManager(path)
        tests = []
        def check(name, condition):
            tests.append((name, bool(condition)))
            print(('PASS' if condition else 'FAIL') + ' | ' + name)
        check('20 個車位', len(m.get_all_spaces()) == 20)
        check('住戶推薦 A01', m.recommend_space('resident') == 'A01')
        check('訪客推薦 B01', m.recommend_space('visitor') == 'B01')
        check('空白車牌阻擋', not m.vehicle_entry('', 'resident')['success'])
        check('格式錯誤阻擋', not m.vehicle_entry('###', 'resident')['success'])
        r = m.vehicle_entry(' abc-1234 ', 'resident')
        check('住戶進場與標準化', r['success'] and r['data']['plate_number']=='ABC-1234' and r['data']['space_id']=='A01')
        check('占用狀態', m.get_all_spaces()[0]['status']=='occupied')
        check('重複車牌（有無連字號）', not m.vehicle_entry('abc1234','visitor')['success'])
        check('車位重複占用', not m.vehicle_entry('DEF-5678','resident','A01')['success'])
        check('錯誤身分', not m.vehicle_entry('DEF-5678','other')['success'])
        check('不存在車位', not m.vehicle_entry('DEF-5678','resident','Z99')['success'])
        check('禁止訪客占用住戶位', not m.vehicle_entry('DEF-5678','visitor','A02')['success'])
        check('無障礙資格不足', not m.vehicle_entry('DEF-5678','visitor','C01')['success'])
        r = m.vehicle_entry('DEF-5678','visitor','C01',True)
        check('手動選擇無障礙位', r['success'] and r['data']['space_id']=='C01')
        check('訪客自動分配不占無障礙位', m.vehicle_entry('GHI-9012','visitor')['data']['space_id']=='B01')
        check('自動推薦更新', m.recommend_space('visitor')=='B02')
        check('手動選擇住戶位', m.vehicle_entry('JKL-3456','resident','A05')['data']['space_id']=='A05')
        check('查無離場紀錄', not m.vehicle_exit('ZZZ-9999')['success'])
        r = m.vehicle_exit('ABC1234')
        check('離場時間及秒數', r['success'] and r['data']['exit_time'] is not None and r['data']['duration_seconds']>=0)
        check('離場釋放車位', m.get_all_spaces()[0]['status']=='available')
        check('重複離場阻擋', not m.vehicle_exit('ABC-1234')['success'])
        check('歷史紀錄保留', len(m.get_parking_records())==4 and len(m.get_active_vehicles())==3)
        m = ParkingManager(path)
        check('重新啟動保留資料', len(m.get_parking_records())==4 and len(m.get_all_spaces())==20)
        check('離場後可再次進場', m.vehicle_entry('ABC-1234','resident')['success'])
        for n in range(5):
            assert m.vehicle_entry(f'VIS-{1000+n}','visitor')['success']
        check('訪客車位額滿', m.recommend_space('visitor') is None and not m.vehicle_entry('VIS-9999','visitor')['success'])
        check('有資格仍可手動選無障礙位', m.vehicle_entry('VIS-9999','visitor','C02',True)['success'])
        print(f'\n{sum(passed for _,passed in tests)}/{len(tests)} 項通過')
        return 0 if all(passed for _,passed in tests) else 1


if __name__ == '__main__':
    raise SystemExit(main())
