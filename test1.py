#Replit
##############################################################################
#############################################################################
# bybit api
from pybit.unified_trading import HTTP
import pandas as pd
import time
from datetime import datetime, timedelta
import calendar
import pytz
import decimal
import re
import requests
import math
import numpy
from decimal import Decimal
import os

invest_usdt = 4
retry_num = 3
check_order_list = []
##############################################################################
##############################################################################
kst = pytz.timezone("Asia/Seoul")
time_str = "2026-07-02,11:30"
dt = datetime.strptime(time_str, "%Y-%m-%d,%H:%M")
dt = kst.localize(dt)
origin_time = int(dt.timestamp() * 1000)
##############################################################################
reset_time = int((int(time.time()) - (7 * 24 * 60 * 60)) * 1000)
limit_time = int((int(time.time()) - (6 * 24 * 60 * 60)) * 1000)
final_time = int((int(time.time()) - (5 * 24 * 60 * 60)) * 1000)
#start_time = int(int(time.time()) * 1000)
if(origin_time >= reset_time): start_time = origin_time
else: start_time = reset_time
##############################################################################
##############################################################################
chat_id = os.getenv("chat_id")
order_id = os.getenv("order_id")
session = HTTP(
    testnet=False,
    max_retries=10,
    retry_delay=15,
  )
##############################################################################
tickers = session.get_tickers(category="linear")['result']['list']
time.sleep(1)
df = pd.DataFrame(tickers)
df['turnover24h'] = df['turnover24h'].astype(float)
df['lastPrice'] = df['lastPrice'].astype(float)
df['price24hPcnt'] = df['price24hPcnt'].astype(float)
trun_list = df.sort_values('turnover24h', key=lambda x: x.abs(), ascending=False, ignore_index=True)
#trun_list = df.sort_values('price24hPcnt', key=lambda x: x.abs(), ascending=False, ignore_index=True)
trun_symbols = trun_list["symbol"].tolist()
added_trun = trun_list[(trun_list['lastPrice'] < (invest_usdt * 2))]

added_symbols1 = added_trun["symbol"].tolist()
added_symbols2 = added_trun["price24hPcnt"].tolist()
added_symbols3 = added_trun["turnover24h"].tolist()
print(len(added_symbols1))
#print(added_symbols1[:30])
#print(added_symbols3[:30])
#print(added_symbols2[:30])
added_symbols = added_symbols1.copy()

#sort_list = df.sort_values('price24hPcnt', key=lambda x: x.abs(), ascending=False, ignore_index=True)
#sort_symbols = sort_list["symbol"].tolist()
#print(len(sort_symbols))
#added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2))]
#added_symbols1 = added_list["symbol"].tolist()
#added_symbols2 = added_list["price24hPcnt"].tolist()
#added_symbols3 = added_list["turnover24h"].tolist()
#print(added_symbols1[:30])
#print(added_symbols3[:30])
#print(added_symbols2[:30])

#added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2)) & (sort_list['turnover24h'] > 3e7)]
# added_list = sort_list[(sort_list['lastPrice'] > 0.01) & (sort_list['lastPrice'] < 2) & (sort_list['turnover24h'] > 3e+07)]
# added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2))]
#added_symbols = added_list["symbol"].tolist()
#added_symbols = added_symbols1.copy()

print(added_symbols[:30])
#############################################################################
def search_calc(sym_bol):
  order_position = 9
  cal_result = 0

  instruments_info = session.get_instruments_info(category="linear",symbol=sym_bol)['result']['list']
  tick_size = pd.DataFrame(instruments_info)['priceFilter'][0]['tickSize']
  symbol_type = pd.DataFrame(instruments_info)['symbolType'][0]
  print(sym_bol, symbol_type)


  itv_list = [3, 5, 15, 30, 60, 120, 240, 360, 720]
  for itv in itv_list:
#-------------------------------------------------------------------------------
    get_kline=session.get_kline(category="linear",symbol=sym_bol,interval=str(itv),limit=1000)['result']['list']
    time.sleep(1)
    kline = pd.DataFrame(get_kline)
    t_list,o_list,h_list,l_list,c_list,v_list,p_list = [],[],[],[],[],[],[]
    for i in range(len(kline[0])):
      t_list.append(int(kline[0][i]))
      o_list.append(float(kline[1][i]))
      h_list.append(float(kline[2][i]))
      l_list.append(float(kline[3][i]))
      c_list.append(float(kline[4][i]))
      v_list.append(float(kline[5][i]))
      p_list.append(float(kline[6][i]))
#-------------------------------------------------------------------------------
    a = Decimal(int(c_list[0] / float(tick_size))) * Decimal(tick_size)
#    print(a)
    max_lever, min_lever, cal_lever = 5, 10, 99
    upp_lever, low_lever = 99, 99
    sta = 0
    max_diff = c_list[sta] * 0.5 / max_lever
    min_diff = c_list[sta] * 0.5 / min_lever
    cal_max, cal_min = max(h_list[sta:]), min(l_list[sta:])
    xnum = h_list[sta:].index(cal_max) + sta
    nnum = l_list[sta:].index(cal_min) + sta
    upp_vol, low_vol = [], []
    upp_num, low_num, min_dif, min_num = 0, 0, 100, 0
#    for fr in range(sta, len(t_list)):
#        fr_max, fr_min = max(h_list[sta:fr+1]), min(l_list[sta:fr+1])
#        fr_diff = fr_max - fr_min
#        if(h_list[fr] != l_list[fr]):
#            mid_vol = c_list[fr] - o_list[fr]
#            pol_cal = (mid_vol / (h_list[fr] - l_list[fr])) * p_list[fr]
#        else: pol_cal = 0
#        upp_vol.append(max(pol_cal, 0))
#        low_vol.append(min(pol_cal, 0))
#        upp_sum, low_sum = sum(upp_vol), sum(low_vol)
#        if((abs(upp_sum) + abs(low_sum) == 0)): vol_dif = 100
#        else: vol_dif = (upp_sum + low_sum) / (abs(upp_sum) + abs(low_sum)) * 100

#        if(fr_diff >= max_diff) and (abs(vol_dif) < 10):
#            if(abs(min_dif) > abs(vol_dif)):
#                min_dif = vol_dif
#                min_num = fr
#            order_position = 5
#    if(sta >= min_num+1): continue
#    dif_max, dif_min = max(c_list[sta:min_num+1]), min(c_list[sta:min_num+1])
#    if(dif_max == dif_min):
#        pri_dif = 100
#        pri_lever = 99
#    else: 
#        pri_dif = (c_list[sta] - c_list[min_num]) / (dif_max - dif_min) * 100
#        pri_lever = c_list[sta] * 0.5 / (dif_max - dif_min)
    
#    print(sym_bol, itv, min_num,round(vol_dif,2), round(min_dif,2), round(pri_dif,2))
#    print(c_list[min_num], c_list[sta], c_list[0], round(pri_lever,2))
#    if(order_position != 5): continue

    std_max, std_min = max(h_list[sta:]), min(l_list[sta:])
    std_xnum = h_list[sta:].index(std_max) + sta
    std_nnum = l_list[sta:].index(std_min) + sta
    lim_num = min(std_xnum, std_nnum) + 1
    while True:
        std_max, std_min = max(h_list[sta:lim_num]), min(l_list[sta:lim_num])
        std_xnum = h_list[sta:lim_num].index(std_max) + sta
        std_nnum = l_list[sta:lim_num].index(std_min) + sta
        std_diff = std_max - std_min
        if(std_xnum == std_nnum): break
        if(std_diff <= max_diff): break
#        print(std_xnum, std_nnum)
        lim_num = min(std_xnum, std_nnum) + 1
    frn_num, bak_num = min(std_xnum, std_nnum), max(std_xnum, std_nnum)
    frn_sum = sum(v_list[sta:frn_num])
    bak_sum = sum(v_list[frn_num:bak_num])
    if(bak_sum == 0): frn_sper = 0
    else: frn_sper = frn_sum / bak_sum * 100
#    print(frn_num, bak_num, frn_sum, bak_sum)

    frn_vol, bak_vol = 0, 0
    for frn in range(sta, frn_num):
         if(h_list[frn] != l_list[frn]):
             mid_vol = c_list[frn] - o_list[frn]
             mid_cal = (mid_vol / (h_list[frn] - l_list[frn])) * v_list[frn]
             frn_vol = frn_vol + mid_cal
    for bak in range(frn_num, bak_num):
         if(h_list[bak] != l_list[bak]):
             mid_vol = c_list[bak] - o_list[bak]
             mid_cal = (mid_vol / (h_list[bak] - l_list[bak])) * v_list[bak]
             bak_vol = bak_vol + mid_cal
    if(bak_vol == 0): frn_vper = 0
    else: frn_vper = abs(frn_vol) / abs(bak_vol) * 100
    min_price, max_price = min(l_list[bak_num], l_list[frn_num]), max(h_list[bak_num], h_list[frn_num])
    if(c_list[bak_num] == c_list[frn_num]): now_per = 50
    else: now_per = (c_list[sta] - min_price) / (max_price - min_price) * 100
    if(std_diff == 0): std_lever = 99
    else: std_lever = c_list[sta] * 0.5 / std_diff
    print(sym_bol, itv, 'frn_sum_vol:', round(frn_sper,2), round(frn_vper,2),frn_num, bak_num, round(now_per,2))
    print(c_list[bak_num], c_list[frn_num], c_list[sta], c_list[0], round(std_lever,2))
    print(int(bak_vol), int(frn_vol))
#    if(std_diff < min_diff): continue

    break
#-------------------------------------------------------------------------------
  order_return = [order_position]
  return(order_return)
total_results = [0, 0, 0, 0, 0]
for sym_bol in added_symbols[:30]:
    order_return = search_calc(sym_bol)
#    print(sym_bol, 'finish')
    if(order_return[0] == 1): total_results[0] += 1
    if(order_return[0] == 2): total_results[1] += 1
    if(order_return[0] == 3): total_results[2] += 1
    if(order_return[0] == 4): total_results[3] += 1
    if(order_return[0] == 7): total_results[4] += 1
#    if(order_return[0] in (1, 2, 3, 4)): total_results[0] = total_results[0] + 1
#    if(order_return[0] in (1, 2, 3, 4)): total_results[1] = total_results[1] + 1
print(total_results)
##############################################################################
# #############################################################################
# # bybit api
# from pybit.unified_trading import HTTP
# import pandas as pd
# import time
# from datetime import datetime, timedelta
# import calendar
# import pytz
# import decimal
# import re
# import requests
# import math
# import numpy
# from decimal import Decimal
# import os

# invest_usdt = 4
# retry_num = 3
# check_order_list = []
# ##############################################################################
# ##############################################################################
# kst = pytz.timezone("Asia/Seoul")
# time_str = "2026-07-02,11:30"
# dt = datetime.strptime(time_str, "%Y-%m-%d,%H:%M")
# dt = kst.localize(dt)
# origin_time = int(dt.timestamp() * 1000)
# ##############################################################################
# reset_time = int((int(time.time()) - (7 * 24 * 60 * 60)) * 1000)
# limit_time = int((int(time.time()) - (6 * 24 * 60 * 60)) * 1000)
# final_time = int((int(time.time()) - (5 * 24 * 60 * 60)) * 1000)
# #start_time = int(int(time.time()) * 1000)
# if(origin_time >= reset_time): start_time = origin_time
# else: start_time = reset_time
# ##############################################################################
# ##############################################################################
# chat_id = os.getenv("chat_id")
# order_id = os.getenv("order_id")
# session = HTTP(
#     testnet=False,
#     max_retries=10,
#     retry_delay=15,
#   )
# ##############################################################################
# tickers = session.get_tickers(category="linear")['result']['list']
# time.sleep(1)
# df = pd.DataFrame(tickers)
# df['turnover24h'] = df['turnover24h'].astype(float)
# df['lastPrice'] = df['lastPrice'].astype(float)
# df['price24hPcnt'] = df['price24hPcnt'].astype(float)
# #trun_list = df.sort_values('turnover24h', key=lambda x: x.abs(), ascending=False, ignore_index=True)
# trun_list = df.sort_values('price24hPcnt', key=lambda x: x.abs(), ascending=False, ignore_index=True)
# trun_symbols = trun_list["symbol"].tolist()
# added_trun = trun_list[(trun_list['lastPrice'] < (invest_usdt * 2))]

# added_symbols1 = added_trun["symbol"].tolist()
# added_symbols2 = added_trun["price24hPcnt"].tolist()
# added_symbols3 = added_trun["turnover24h"].tolist()
# print(len(added_symbols1))
# #print(added_symbols1[:30])
# #print(added_symbols3[:30])
# #print(added_symbols2[:30])
# added_symbols = added_symbols1.copy()

# #sort_list = df.sort_values('price24hPcnt', key=lambda x: x.abs(), ascending=False, ignore_index=True)
# #sort_symbols = sort_list["symbol"].tolist()
# #print(len(sort_symbols))
# #added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2))]
# #added_symbols1 = added_list["symbol"].tolist()
# #added_symbols2 = added_list["price24hPcnt"].tolist()
# #added_symbols3 = added_list["turnover24h"].tolist()
# #print(added_symbols1[:30])
# #print(added_symbols3[:30])
# #print(added_symbols2[:30])

# #added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2)) & (sort_list['turnover24h'] > 3e7)]
# # added_list = sort_list[(sort_list['lastPrice'] > 0.01) & (sort_list['lastPrice'] < 2) & (sort_list['turnover24h'] > 3e+07)]
# # added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2))]
# #added_symbols = added_list["symbol"].tolist()
# #added_symbols = added_symbols1.copy()

# print(added_symbols[:30])
# #############################################################################
# def search_calc(sym_bol):
#   order_position = 9
#   cal_result = 0

#   instruments_info = session.get_instruments_info(category="linear",symbol=sym_bol)['result']['list']
#   tick_size = pd.DataFrame(instruments_info)['priceFilter'][0]['tickSize']
#   symbol_type = pd.DataFrame(instruments_info)['symbolType'][0]
#   print(sym_bol, symbol_type)

#   itv_list = [3, 5, 15, 30, 60, 120, 240, 360, 720]
#   for itv in itv_list:
# #-------------------------------------------------------------------------------
#     get_kline=session.get_kline(category="linear",symbol=sym_bol,interval=str(itv),limit=1000)['result']['list']
#     time.sleep(1)
#     kline = pd.DataFrame(get_kline)
#     t_list,o_list,h_list,l_list,c_list,v_list,p_list = [],[],[],[],[],[],[]
#     for i in range(len(kline[0])):
#       t_list.append(int(kline[0][i]))
#       o_list.append(float(kline[1][i]))
#       h_list.append(float(kline[2][i]))
#       l_list.append(float(kline[3][i]))
#       c_list.append(float(kline[4][i]))
#       v_list.append(float(kline[5][i]))
#       p_list.append(float(kline[6][i]))
# #-------------------------------------------------------------------------------
#     max_lever, min_lever, cal_lever = 5, 10, 99
#     upp_lever, low_lever = 99, 99
#     sta = 0
#     max_diff = c_list[sta] * 0.5 / max_lever
#     min_diff = c_list[sta] * 0.5 / min_lever
#     cal_max, cal_min = max(h_list[sta:]), min(l_list[sta:])
#     xnum = h_list[sta:].index(cal_max) + sta
#     nnum = l_list[sta:].index(cal_min) + sta
#     cal_diff = float(int(Decimal(cal_max - cal_min) / Decimal(tick_size)) * Decimal(tick_size))
# #    if(cal_diff <= (max_diff * 1)): continue
#     cal_lever = c_list[sta] * 0.5 / cal_diff
#     cal_per = cal_diff / max_diff * 100
#     limit_diff = cal_diff

# #     pol_list = [0] * len(t_list)
# #     mol_list = [0] * len(t_list)
# #     vol_list = [0] * len(t_list)
# #     ol = 0
# #     for vol in range(len(t_list)-1,sta-1,-1):
# #         if(h_list[vol] != l_list[vol]):
# #             mid_vol = c_list[vol] - o_list[vol]
# #             pol_cal = (mid_vol / (h_list[vol] - l_list[vol])) * v_list[vol]
# #         else: pol_cal = 0
# #         if(pol_cal > 0): pol_list[ol], mol_list[ol] = int(pol_cal), 0
# #         if(pol_cal < 0): mol_list[ol], pol_list[ol] = int(pol_cal), 0
# #         ol += 1
# #     for sol in range(len(t_list)):
# #         vol_list[sol] = sum(pol_list[:sol+1]) + sum(mol_list[:sol+1])

#     gap_num = int(cal_diff / float(tick_size))
#     if(gap_num > 100): gap_num = 100
#     step_range = float(tick_size) * gap_num
#     num = 0
#     step_num = []
#     while True:
#         step_gap = cal_min + step_range * num
#         step_num.append(step_gap)
#         num = num + 1
#         if(step_num[-1] >= cal_max): break

#     st_num, la_num = int(len(t_list) * 0.0), int(len(t_list) * 0.5)
# #    st_num, la_num = 0, 100
#     now_list, max_list, vol_list, res_list, dif_list, gap_list = [], [], [], [], [], []
#     num_list = []
#     range_num = [0] * (len(step_num) - 1)
#     range_vol = range_num.copy()
#     pol_list, mol_list = [], []
#     for cal in range(la_num-1,st_num-1,-1):
#         for num in range(len(range_num)):
#             if(l_list[cal] <= step_num[num + 1] and h_list[cal] >= step_num[num]):
#                 range_num[num] += 1

#             if(h_list[cal] > l_list[cal]):
#                 over_lap = max(0, min(h_list[cal], step_num[num + 1]) - max(l_list[cal], step_num[num]))
#                 cal_vol = over_lap / (h_list[cal] - l_list[cal]) * v_list[cal]
#                 range_vol[num] = range_vol[num] + cal_vol
#             else:
#                 if(step_num[num] <= h_list[cal] < step_num[num + 1]): cal_vol = v_list[cal]
#                 else: cal_vol = 0
#                 range_vol[num] = range_vol[num] + cal_vol
#             if(step_num[num] <= c_list[sta] < step_num[num + 1]): now_point = num

#     num_diff = abs(c_list[st_num] - c_list[la_num])
#     num_lever = 15
#     if(num_diff != 0): num_lever = c_list[st_num] * 0.5 / num_diff
#     if(abs(num_lever) > 15): num_lever = 15
#     dif_list.append(round(num_lever, 2))

#     max_vol = max(range_vol)
#     mx_v_num = range_vol.index(max_vol)
#     max_num = max(range_num)
#     mx_n_num = range_num.index(max_num)
#     ex_max_point = (step_num[mx_v_num] + step_num[mx_v_num + 1]) * 0.5
# #    max_point = float(Decimal(int(ex_max_point / float(tick_size))) * Decimal(tick_size))
#     max_point = ex_max_point
#     max_list.append(max_point)
#     now_list.append(c_list[st_num])

#     cal_gap = min(abs(max_point - cal_max), abs(max_point - cal_min), min_diff)
#     upp_gap, low_gap = max_point + cal_gap, max_point - cal_gap
#     apply_num = 0
#     for cal in range(la_num - 1, st_num - 1, -1):
#         open_price = o_list[cal]
#         close_price = c_list[cal]
#         candle_range = h_list[cal] - l_list[cal]
#         overlap = max(
#             0,
#             min(upp_gap, max(open_price, close_price))
#             - max(low_gap, min(open_price, close_price)))
#         direction = (
#             1 if close_price > open_price
#             else -1 if close_price < open_price
#             else 0)
#         pol_cal = (
#             direction * overlap / candle_range * v_list[cal]
#             if candle_range > 0
#             else 0)
#         value = int(pol_cal)
#         pol_list.append(max(value, 0))
#         mol_list.append(min(value, 0))
#         if(pol_list[-1] != 0 or mol_list[-1] != 0): apply_num += 1

#     vol_list.append(sum(pol_list) + sum(mol_list))
#     upp_sum, low_sum = sum(pol_list) + sum(mol_list), abs(sum(pol_list)) + abs(sum(mol_list))
#     if(sum(mol_list) == 0): upp_per = 100
#     else: upp_per = abs(sum(pol_list)) / abs(sum(mol_list)) * 100
#     if(sum(pol_list) == 0): low_per = 100
#     else: low_per = abs(sum(mol_list)) / abs(sum(pol_list)) * 100
#     if(low_sum == 0): vol_per = 100
#     else: vol_per = upp_sum / low_sum * 100
#     cal_gap_per = (cal_gap * 2) / cal_diff * 100
#     c_std_per = (c_list[0] - cal_min) / cal_diff * 100 
#     p_std_per = (max_point - cal_min) / cal_diff * 100 

#     pon_list, mon_list = [], []
#     for vol in range(la_num - 1, st_num - 1, -1):
#         if(h_list[vol] != l_list[vol]):
#             mid_vol = c_list[vol] - o_list[vol]
#             pol_cal = (mid_vol / (h_list[vol] - l_list[vol])) * v_list[vol]
#         else: pol_cal = 0
#         value = int(pol_cal)
#         pon_list.append(max(value, 0))
#         mon_list.append(min(value, 0))
#     ton_sum = abs(sum(pon_list)) + abs(sum(mon_list))
#     if(sum(mon_list) == 0): upn_per = 100
#     else: upn_per = abs(sum(pon_list)) / abs(sum(mon_list)) * 100
#     if(sum(pon_list) == 0): lon_per = 100
#     else: lon_per = abs(sum(mon_list)) / abs(sum(pon_list)) * 100

#     for point in range(la_num - 1, st_num - 1, -1):
#         if(h_list[point] >= max_point >= l_list[point]): break
#     if(point == 0): pot_maxp, pot_minp = cal_max, cal_min
#     else: pot_maxp, pot_minp = max(h_list[:point]), min(l_list[:point])
#     pot_diff = pot_maxp - pot_minp
#     if(pot_diff == 0): pot_lever = 99
#     else: pot_lever = c_list[st_num] * 0.5 / pot_diff
#     if(abs(max_point - pot_maxp) == 0): maxp_lever = 99
#     else: maxp_lever = c_list[st_num] * 0.5 / abs(max_point - pot_maxp)
#     if(abs(max_point - pot_minp) == 0): minp_lever = 99
#     else: minp_lever = c_list[st_num] * 0.5 / abs(max_point - pot_minp)

#     if(abs(c_list[st_num] - pot_maxp) == 0): maxc_lever = 99
#     else: maxc_lever = c_list[st_num] * 0.5 / abs(c_list[st_num] - pot_maxp)
#     if(abs(c_list[st_num] - pot_minp) == 0): minc_lever = 99
#     else: minc_lever = c_list[st_num] * 0.5 / abs(c_list[st_num] - pot_minp)

#     pot_list, mot_list = [], []
#     for vol in range(point - 1, st_num - 1, -1):
#         if(h_list[vol] != l_list[vol]):
#             mid_vol = c_list[vol] - o_list[vol]
#             pol_cal = (mid_vol / (h_list[vol] - l_list[vol])) * v_list[vol]
#         else: pol_cal = 0
#         value = int(pol_cal)
#         pot_list.append(max(value, 0))
#         mot_list.append(min(value, 0))
#     tot_sum = abs(sum(pot_list)) + abs(sum(mot_list))
#     if(sum(mot_list) == 0): upt_per = 100
#     else: upt_per = abs(sum(pot_list)) / abs(sum(mot_list)) * 100
#     if(sum(pot_list) == 0): lot_per = 100
#     else: lot_per = abs(sum(mot_list)) / abs(sum(pot_list)) * 100

#     sum_per = tot_sum / ton_sum * 100

#     if(vol_list[-1] > 0): mx_z_num = 1
#     else: mx_z_num = -1
#     num_list.append([mx_v_num, mx_n_num, mx_z_num])

#     gap_diff = abs(now_list[-1] - max_list[-1])
#     gap_lever = 15
#     if(gap_diff != 0): gap_lever = c_list[sta] * 0.5 / gap_diff
#     if(gap_lever > 15): gap_lever = 15
#     gap_list.append(round(gap_lever, 2))

#     st_num = st_num - 1
#     la_num = la_num - 1

#     if(now_list[-1] > max_list[-1]) and (vol_list[-1] > 0): res_list.append(1)
#     elif(now_list[-1] < max_list[-1]) and (vol_list[-1] < 0): res_list.append(-1)
#     else: res_list.append(0)
#     st_num = int(len(t_list) * 0.5)  
#     reversed_list = c_list[:len(t_list)-st_num][::-1]
# #    print(sym_bol, gap_lever)
# #    print(sym_bol, reversed_list)
# #    print(sym_bol, max_list)
# #    print(sym_bol, vol_list)
# #    print(sym_bol, res_list)
# #    print(sym_bol, dif_list)
# #    print(sym_bol, gap_list)
#     print(sym_bol, max_point, point)
#     print(sym_bol, round(pot_lever,2), round(maxp_lever,2), round(minp_lever,2), round(maxc_lever,2), round(minc_lever,2), round(gap_lever, 2))
#     print(sym_bol, round(upn_per,2), round(lon_per,2), round(upt_per,2), round(lot_per,2), round(sum_per,2))
#     break
# #-------------------------------------------------------------------------------
#   order_return = [order_position]
#   return(order_return)
# total_results = [0, 0, 0, 0, 0]
# for sym_bol in added_symbols[:30]:
#     order_return = search_calc(sym_bol)
# #    print(sym_bol, 'finish')
#     if(order_return[0] == 1): total_results[0] += 1
#     if(order_return[0] == 2): total_results[1] += 1
#     if(order_return[0] == 3): total_results[2] += 1
#     if(order_return[0] == 4): total_results[3] += 1
#     if(order_return[0] == 7): total_results[4] += 1
# #    if(order_return[0] in (1, 2, 3, 4)): total_results[0] = total_results[0] + 1
# #    if(order_return[0] in (1, 2, 3, 4)): total_results[1] = total_results[1] + 1
# print(total_results)
##############################################################################
#############################################################################
# # bybit api
# from pybit.unified_trading import HTTP
# import pandas as pd
# import time
# from datetime import datetime, timedelta
# import calendar
# import pytz
# import decimal
# import re
# import requests
# import math
# import numpy
# from decimal import Decimal
# import os

# invest_usdt = 4
# retry_num = 3
# check_order_list = []
# ##############################################################################
# ##############################################################################
# kst = pytz.timezone("Asia/Seoul")
# time_str = "2026-07-02,11:30"
# dt = datetime.strptime(time_str, "%Y-%m-%d,%H:%M")
# dt = kst.localize(dt)
# origin_time = int(dt.timestamp() * 1000)
# ##############################################################################
# reset_time = int((int(time.time()) - (7 * 24 * 60 * 60)) * 1000)
# limit_time = int((int(time.time()) - (6 * 24 * 60 * 60)) * 1000)
# final_time = int((int(time.time()) - (5 * 24 * 60 * 60)) * 1000)
# #start_time = int(int(time.time()) * 1000)
# if(origin_time >= reset_time): start_time = origin_time
# else: start_time = reset_time
# ##############################################################################
# ##############################################################################
# chat_id = os.getenv("chat_id")
# order_id = os.getenv("order_id")
# session = HTTP(
#     testnet=False,
#     max_retries=10,
#     retry_delay=15,
#   )
# ##############################################################################
# tickers = session.get_tickers(category="linear")['result']['list']
# time.sleep(1)
# df = pd.DataFrame(tickers)
# df['turnover24h'] = df['turnover24h'].astype(float)
# df['lastPrice'] = df['lastPrice'].astype(float)
# df['price24hPcnt'] = df['price24hPcnt'].astype(float)
# #trun_list = df.sort_values('turnover24h', key=lambda x: x.abs(), ascending=False, ignore_index=True)
# trun_list = df.sort_values('price24hPcnt', key=lambda x: x.abs(), ascending=False, ignore_index=True)
# trun_symbols = trun_list["symbol"].tolist()
# added_trun = trun_list[(trun_list['lastPrice'] < (invest_usdt * 2))]

# added_symbols1 = added_trun["symbol"].tolist()
# added_symbols2 = added_trun["price24hPcnt"].tolist()
# added_symbols3 = added_trun["turnover24h"].tolist()
# print(len(added_symbols1))
# #print(added_symbols1[:30])
# #print(added_symbols3[:30])
# #print(added_symbols2[:30])
# added_symbols = added_symbols1.copy()

# #sort_list = df.sort_values('price24hPcnt', key=lambda x: x.abs(), ascending=False, ignore_index=True)
# #sort_symbols = sort_list["symbol"].tolist()
# #print(len(sort_symbols))
# #added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2))]
# #added_symbols1 = added_list["symbol"].tolist()
# #added_symbols2 = added_list["price24hPcnt"].tolist()
# #added_symbols3 = added_list["turnover24h"].tolist()
# #print(added_symbols1[:30])
# #print(added_symbols3[:30])
# #print(added_symbols2[:30])

# #added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2)) & (sort_list['turnover24h'] > 3e7)]
# # added_list = sort_list[(sort_list['lastPrice'] > 0.01) & (sort_list['lastPrice'] < 2) & (sort_list['turnover24h'] > 3e+07)]
# # added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2))]
# #added_symbols = added_list["symbol"].tolist()
# #added_symbols = added_symbols1.copy()

# print(added_symbols[:30])
# #############################################################################
# def search_calc(sym_bol):
#   order_position = 9
#   cal_result = 0

#   instruments_info = session.get_instruments_info(category="linear",symbol=sym_bol)['result']['list']
#   tick_size = pd.DataFrame(instruments_info)['priceFilter'][0]['tickSize']

#   itv_list = [3, 5, 15, 30, 60, 120, 240, 360, 720]
#   for itv in itv_list:
# #-------------------------------------------------------------------------------
#     get_kline=session.get_kline(category="linear",symbol=sym_bol,interval=str(itv),limit=1000)['result']['list']
#     time.sleep(1)
#     kline = pd.DataFrame(get_kline)
#     t_list,o_list,h_list,l_list,c_list,v_list,p_list = [],[],[],[],[],[],[]
#     for i in range(len(kline[0])):
#       t_list.append(int(kline[0][i]))
#       o_list.append(float(kline[1][i]))
#       h_list.append(float(kline[2][i]))
#       l_list.append(float(kline[3][i]))
#       c_list.append(float(kline[4][i]))
#       v_list.append(float(kline[5][i]))
#       p_list.append(float(kline[6][i]))
# #-------------------------------------------------------------------------------
#     max_lever, min_lever, cal_lever = 5, 10, 99
#     upp_lever, low_lever = 99, 99
#     sta = 0
#     max_diff = c_list[sta] * 0.5 / max_lever
#     min_diff = c_list[sta] * 0.5 / min_lever
#     cal_max, cal_min = max(h_list[sta:]), min(l_list[sta:])
#     xnum = h_list[sta:].index(cal_max) + sta
#     nnum = l_list[sta:].index(cal_min) + sta
#     cal_diff = float(int(Decimal(cal_max - cal_min) / Decimal(tick_size)) * Decimal(tick_size))
# #    if(cal_diff <= (max_diff * 1)): continue
#     cal_lever = c_list[sta] * 0.5 / cal_diff
#     cal_per = cal_diff / max_diff * 100
#     limit_diff = cal_diff

# #     pol_list = [0] * len(t_list)
# #     mol_list = [0] * len(t_list)
# #     vol_list = [0] * len(t_list)
# #     ol = 0
# #     for vol in range(len(t_list)-1,sta-1,-1):
# #         if(h_list[vol] != l_list[vol]):
# #             mid_vol = c_list[vol] - o_list[vol]
# #             pol_cal = (mid_vol / (h_list[vol] - l_list[vol])) * v_list[vol]
# #         else: pol_cal = 0
# #         if(pol_cal > 0): pol_list[ol], mol_list[ol] = int(pol_cal), 0
# #         if(pol_cal < 0): mol_list[ol], pol_list[ol] = int(pol_cal), 0
# #         ol += 1
# #     for sol in range(len(t_list)):
# #         vol_list[sol] = sum(pol_list[:sol+1]) + sum(mol_list[:sol+1])

#     gap_num = int(cal_diff / float(tick_size))
#     if(gap_num > 100): gap_num = 100
#     step_range = float(tick_size) * gap_num
#     num = 0
#     step_num = []
#     while True:
#         step_gap = cal_min + step_range * num
#         step_num.append(step_gap)
#         num = num + 1
#         if(step_num[-1] >= cal_max): break

#     st_num, la_num = int(len(t_list) * 0.7), len(t_list)
#     now_list, max_list, vol_list, res_list, dif_list, gap_list = [], [], [], [], [], []
#     num_list = []
#     while True:
#             if(st_num == 0): break
#             range_num = [0] * (len(step_num) - 1)
#             range_vol = range_num.copy()
#             pol_list, mol_list = [], []
#             for cal in range(la_num-1,st_num-1,-1):

# #                if(h_list[cal] != l_list[cal]):
# #                    mid_vol = c_list[cal] - o_list[cal]
# #                    pol_cal = (mid_vol / (h_list[cal] - l_list[cal])) * v_list[cal]
# #                else: pol_cal = 0
# #                if(pol_cal > 0): pol_list.append(int(pol_cal)), mol_list.append(0)
# #                if(pol_cal < 0): mol_list.append(int(pol_cal)), pol_list.append(0)
# #                if(pol_cal == 0): mol_list.append(0), pol_list.append(0)

#                 for num in range(len(range_num)):
#                     if (l_list[cal] <= step_num[num + 1] and h_list[cal] >= step_num[num]):
#                         range_num[num] += 1

#                     if(h_list[cal] > l_list[cal]):
#                         over_lap = max(0, min(h_list[cal], step_num[num + 1]) - max(l_list[cal], step_num[num]))
#                         cal_vol = over_lap / (h_list[cal] - l_list[cal]) * v_list[cal]
#                         range_vol[num] = range_vol[num] + cal_vol
#                     else:
#                         if(step_num[num] <= h_list[cal] < step_num[num + 1]): cal_vol = v_list[cal]
#                         else: cal_vol = 0
#                         range_vol[num] = range_vol[num] + cal_vol
#                     if(step_num[num] <= c_list[sta] < step_num[num + 1]): now_point = num

#             num_diff = abs(c_list[st_num-1] - c_list[la_num-1])
#             num_lever = 15
#             if(num_diff != 0): num_lever = c_list[st_num-1] * 0.5 / num_diff
#             if(abs(num_lever) > 15): num_lever = 15
#             dif_list.append(round(num_lever, 2))

#             max_vol = max(range_vol)
#             mx_v_num = range_vol.index(max_vol)
#             max_num = max(range_num)
#             mx_n_num = range_num.index(max_num)
#             ex_max_point = (step_num[mx_v_num] + step_num[mx_v_num + 1]) * 0.5
#             max_point = float(Decimal(int(ex_max_point / float(tick_size))) * Decimal(tick_size))
#             max_list.append(max_point)
#             now_list.append(c_list[st_num-1])

#             cal_gap = min(abs(max_point - cal_max), abs(max_point - cal_min))
#             upp_gap, low_gap = max_point + cal_gap, max_point - cal_gap

#             for cal in range(la_num - 1, st_num - 1, -1):
#                 open_price = o_list[cal]
#                 close_price = c_list[cal]
#                 candle_range = h_list[cal] - l_list[cal]
#                 overlap = max(
#                     0,
#                     min(upp_gap, max(open_price, close_price))
#                     - max(low_gap, min(open_price, close_price)))
#                 direction = (
#                     1 if close_price > open_price
#                     else -1 if close_price < open_price
#                     else 0)
#                 pol_cal = (
#                     direction * overlap / candle_range * v_list[cal]
#                     if candle_range > 0
#                     else 0)
#                 value = int(pol_cal)
#                 pol_list.append(max(value, 0))
#                 mol_list.append(min(value, 0))

#             vol_list.append(sum(pol_list) + sum(mol_list))

#             if(vol_list[-1] > 0): mx_z_num = 1
#             else: mx_z_num = -1
#             num_list.append([mx_v_num, mx_n_num, mx_z_num])

#             gap_diff = abs(now_list[-1] - max_list[-1])
#             gap_lever = 15
#             if(gap_diff != 0): gap_lever = c_list[sta] * 0.5 / gap_diff
#             if(gap_lever > 15): gap_lever = 15
#             gap_list.append(round(gap_lever, 2))

#             st_num = st_num - 1
#             la_num = la_num - 1

#             if(now_list[-1] > max_list[-1]) and (vol_list[-1] > 0): res_list.append(1)
#             elif(now_list[-1] < max_list[-1]) and (vol_list[-1] < 0): res_list.append(-1)
#             else: res_list.append(0)
#     st_num = int(len(t_list) * 0.3)  
#     reversed_list = c_list[:len(t_list)-st_num][::-1]
# #    print(sym_bol, gap_lever)
# #    print(sym_bol, reversed_list)
# #    print(sym_bol, max_list)
# #    print(sym_bol, vol_list)
# #    print(sym_bol, res_list)
# #    print(sym_bol, dif_list)
# #    print(sym_bol, gap_list)
#     print(sym_bol, num_list)
#     break
# #-------------------------------------------------------------------------------
#   order_return = [order_position]
#   return(order_return)
# total_results = [0, 0, 0, 0, 0]
# for sym_bol in added_symbols[:30]:
#     order_return = search_calc(sym_bol)
# #    print(sym_bol, 'finish')
#     if(order_return[0] == 1): total_results[0] += 1
#     if(order_return[0] == 2): total_results[1] += 1
#     if(order_return[0] == 3): total_results[2] += 1
#     if(order_return[0] == 4): total_results[3] += 1
#     if(order_return[0] == 7): total_results[4] += 1
# #    if(order_return[0] in (1, 2, 3, 4)): total_results[0] = total_results[0] + 1
# #    if(order_return[0] in (1, 2, 3, 4)): total_results[1] = total_results[1] + 1
# print(total_results)
#############################################################################
# # bybit api
# from pybit.unified_trading import HTTP
# import pandas as pd
# import time
# from datetime import datetime, timedelta
# import calendar
# import pytz
# import decimal
# import re
# import requests
# import math
# import numpy
# from decimal import Decimal
# import os

# invest_usdt = 4
# retry_num = 3
# check_order_list = []
# ##############################################################################
# ##############################################################################
# kst = pytz.timezone("Asia/Seoul")
# time_str = "2026-07-02,11:30"
# dt = datetime.strptime(time_str, "%Y-%m-%d,%H:%M")
# dt = kst.localize(dt)
# origin_time = int(dt.timestamp() * 1000)
# ##############################################################################
# reset_time = int((int(time.time()) - (7 * 24 * 60 * 60)) * 1000)
# limit_time = int((int(time.time()) - (6 * 24 * 60 * 60)) * 1000)
# final_time = int((int(time.time()) - (5 * 24 * 60 * 60)) * 1000)
# #start_time = int(int(time.time()) * 1000)
# if(origin_time >= reset_time): start_time = origin_time
# else: start_time = reset_time
# ##############################################################################
# ##############################################################################
# chat_id = os.getenv("chat_id")
# order_id = os.getenv("order_id")
# session = HTTP(
#     testnet=False,
#     max_retries=10,
#     retry_delay=15,
#   )
# ##############################################################################
# tickers = session.get_tickers(category="linear")['result']['list']
# time.sleep(1)
# df = pd.DataFrame(tickers)
# df['turnover24h'] = df['turnover24h'].astype(float)
# df['lastPrice'] = df['lastPrice'].astype(float)
# df['price24hPcnt'] = df['price24hPcnt'].astype(float)
# #trun_list = df.sort_values('turnover24h', key=lambda x: x.abs(), ascending=False, ignore_index=True)
# trun_list = df.sort_values('price24hPcnt', key=lambda x: x.abs(), ascending=False, ignore_index=True)
# trun_symbols = trun_list["symbol"].tolist()
# added_trun = trun_list[(trun_list['lastPrice'] < (invest_usdt * 2))]

# added_symbols1 = added_trun["symbol"].tolist()
# added_symbols2 = added_trun["price24hPcnt"].tolist()
# added_symbols3 = added_trun["turnover24h"].tolist()
# print(len(added_symbols1))
# #print(added_symbols1[:30])
# #print(added_symbols3[:30])
# #print(added_symbols2[:30])
# added_symbols = added_symbols1.copy()

# #sort_list = df.sort_values('price24hPcnt', key=lambda x: x.abs(), ascending=False, ignore_index=True)
# #sort_symbols = sort_list["symbol"].tolist()
# #print(len(sort_symbols))
# #added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2))]
# #added_symbols1 = added_list["symbol"].tolist()
# #added_symbols2 = added_list["price24hPcnt"].tolist()
# #added_symbols3 = added_list["turnover24h"].tolist()
# #print(added_symbols1[:30])
# #print(added_symbols3[:30])
# #print(added_symbols2[:30])

# #added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2)) & (sort_list['turnover24h'] > 3e7)]
# # added_list = sort_list[(sort_list['lastPrice'] > 0.01) & (sort_list['lastPrice'] < 2) & (sort_list['turnover24h'] > 3e+07)]
# # added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2))]
# #added_symbols = added_list["symbol"].tolist()
# #added_symbols = added_symbols1.copy()

# print(added_symbols[:30])
# #############################################################################
# def search_calc(sym_bol):
#   order_position = 9
#   cal_result = 0

#   instruments_info = session.get_instruments_info(category="linear",symbol=sym_bol)['result']['list']
#   tick_size = pd.DataFrame(instruments_info)['priceFilter'][0]['tickSize']

#   itv_list = [3, 5, 15, 30, 60, 120, 240, 360, 720]
#   for itv in itv_list:
# #-------------------------------------------------------------------------------
#     get_kline=session.get_kline(category="linear",symbol=sym_bol,interval=str(itv),limit=1000)['result']['list']
#     time.sleep(1)
#     kline = pd.DataFrame(get_kline)
#     t_list,o_list,h_list,l_list,c_list,v_list,p_list = [],[],[],[],[],[],[]
#     for i in range(len(kline[0])):
#       t_list.append(int(kline[0][i]))
#       o_list.append(float(kline[1][i]))
#       h_list.append(float(kline[2][i]))
#       l_list.append(float(kline[3][i]))
#       c_list.append(float(kline[4][i]))
#       v_list.append(float(kline[5][i]))
#       p_list.append(float(kline[6][i]))
# #-------------------------------------------------------------------------------
#     max_lever, min_lever, cal_lever = 5, 10, 99
#     upp_lever, low_lever = 99, 99
#     sta = 0
#     max_diff = c_list[sta] * 0.5 / max_lever
#     min_diff = c_list[sta] * 0.5 / min_lever
#     cal_max, cal_min = max(h_list[sta:]), min(l_list[sta:])
#     xnum = h_list[sta:].index(cal_max) + sta
#     nnum = l_list[sta:].index(cal_min) + sta
#     cal_diff = float(int(Decimal(cal_max - cal_min) / Decimal(tick_size)) * Decimal(tick_size))
#     if(cal_diff <= (max_diff * 1)): continue
#     cal_lever = c_list[sta] * 0.5 / cal_diff
#     cal_per = cal_diff / max_diff * 100
#     limit_diff = cal_diff

#     max_price, min_price = c_list[0] + (max_diff * 2), c_list[0] - (max_diff * 2)
# #    for std in range(len(t_list)-1,sta-1,-1):
# #        if(h_list[std] <= max_price) and (l_list[std] >= min_price): break
#     for std in range(len(t_list)):
# #        if(h_list[std] > max_price) or (l_list[std] < min_price): break
#         std_max, std_min = max(h_list[sta:std+1]), min(l_list[sta:std+1])
#         std_diff = std_max - std_min
#         std_x_diff, std_n_diff = abs(c_list[sta] - std_max), abs(c_list[sta] - std_min)
#         std_min_diff, std_max_diff = min(std_n_diff, std_x_diff), max(std_n_diff, std_x_diff)
#         xnum = h_list[sta:std+1].index(std_max) + sta
#         nnum = l_list[sta:std+1].index(std_min) + sta
#         if(std_diff >= abs(max_price - min_price)): break
# #    print(std)
#     gap_num = int(std_diff / float(tick_size))
# #    print(sym_bol, gap_num)
#     if(gap_num > 100): gap_num = 100
#     step_range = float(int((std_diff / gap_num) / float(tick_size)) * Decimal(tick_size))
# #    step_range = float(tick_size) * gap_num
#     num = 0
#     step_num = []
#     now_point = 0
#     while True:
#         step_gap = float(int(Decimal(std_min + step_range * num) / Decimal(tick_size)) * Decimal(tick_size))
#         step_num.append(step_gap)
#         num = num + 1
#         if(step_num[-1] >= std_max): break
# #    print(len(step_num))
#     range_num = [0] * (len(step_num) - 1)
#     range_vol = range_num.copy()
#     for cal in range(std - 1):
# #    for cal in range(len(t_list)):
#         for num in range(len(range_num)):
#             if (l_list[cal] <= step_num[num + 1] and h_list[cal] >= step_num[num]):
#                 range_num[num] += 1

#             if(h_list[cal] > l_list[cal]):
#                 over_lap = max(0, min(h_list[cal], step_num[num + 1]) - max(l_list[cal], step_num[num]))
#                 cal_vol = over_lap / (h_list[cal] - l_list[cal]) * v_list[cal]
#                 range_vol[num] = range_vol[num] + cal_vol
#             else:
#                 if(step_num[num] <= h_list[cal] < step_num[num + 1]): cal_vol = v_list[cal]
#                 else: cal_vol = 0
#                 range_vol[num] = range_vol[num] + cal_vol
#             if(step_num[num] <= c_list[sta] < step_num[num + 1]): now_point = num

#     sum_vol = sum(range_vol)
#     vol_list = [0] * len(range_vol)
#     for vol in range(len(range_vol)):
#         vol_per = (range_vol[vol] / sum_vol) * 100
#         vol_list[vol] = round(vol_per, 2)
#     max_vol = max(range_vol)
#     mx_v_num = range_vol.index(max_vol)
#     ex_max_point = (step_num[mx_v_num] + step_num[mx_v_num + 1]) * 0.5
#     max_point = float(Decimal(int(ex_max_point / float(tick_size))) * Decimal(tick_size))
#     if(abs(max_point - c_list[sta]) == 0): point_lever = 99
#     else: point_lever = c_list[sta] * 0.5 / abs(max_point - c_list[sta])

# #     for upp in range(now_point, len(range_vol)):
# #         upp_vol = sum(range_vol[now_point:upp+1])
# #         upp_per = upp_vol / sum_vol * 100
# #         if(upp_per > 30): break
# #     for low in range(now_point, -1, -1):
# #         low_vol = sum(range_vol[low:now_point+1])
# #         low_per = low_vol / sum_vol * 100
# #         if(low_per > 30): break
# #     if(max(upp_per, low_per, 30) == 30): continue

# #     lower_limit = step_num[low] - (min_diff * 0.2)
# #     upper_limit = step_num[upp] + (min_diff * 0.2)
# #     upp_diff = abs(c_list[sta] - upper_limit)
# #     low_diff = abs(c_list[sta] - lower_limit)
# #     if(upp_diff != 0): upp_lever = c_list[sta] * 0.5 / upp_diff
# #     if(low_diff != 0): low_lever = c_list[sta] * 0.5 / low_diff

# #     order_position = 8
# #     if(min(upp_per, low_per, 30) == 30):
# #         if(abs(upp - now_point) < abs(low - now_point)): order_position = 1
# #         if(abs(upp - now_point) > abs(low - now_point)): order_position = 2        
# #         if(abs(upp - now_point) == abs(low - now_point)): order_position = 7
# #     if(upp_per > 30 > low_per): order_position = 5
# #     if(upp_per < 30 < low_per): order_position = 6
# #     cal_lever = min(upp_lever, low_lever)
# #     if(cal_lever < max_lever):
# #         if(order_position == 1): order_position = 3
# #         if(order_position == 2): order_position = 4
# #     mid_per = max(upp_diff, low_diff) / cal_diff * 100
# #     std_per = std_diff / cal_diff * 100
# #     print(sym_bol, itv, order_position, round(cal_lever,2))
# # #    print(sym_bol, c_list[sta], cal_max, cal_min, std_max, std_min)
# # #    print(sym_bol, cal_diff, step_range, len(step_num))
# #     print(sym_bol, itv, round(upp_lever,2), round(low_lever,2))
# #     print(sym_bol, step_num[now_point], std_max, std_min, step_num[upp], step_num[low])
# #     print(sym_bol, len(step_num), now_point, upp, round(mid_per, 2), low, round(std_per, 2))
# #     if(min(upp_lever, low_lever) > min_lever): continue
# # #     print(vol_list)


#     mid_list = [0] * len(range_vol)
#     mid_vlist = [0] * len(range_vol)
#     fr = 0
#     while True:
#         for mid in range(fr, len(range_vol)):
#             mid_vol = sum(range_vol[fr:mid+1])
#             mid_per = mid_vol / sum_vol * 100
#             if(mid_per >= 30):
#                 mid_list[fr] = mid
#                 mid_vlist[fr] = mid_vol
#                 break
#         if(mid_list[fr] == 0): break
#         fr += 1
#     fr_num = mid_vlist.index(max(mid_vlist))
#     cal_vol = sum(range_vol[fr_num:mid_list[fr_num]+1])
#     cal_per = cal_vol / sum_vol * 100
#     min_margin = min_diff * 0.2
#     mid_min, mid_max = step_num[fr_num] - min_margin, step_num[mid_list[fr_num]+1] + min_margin
#     min_num, max_num = fr_num, mid_list[fr_num]+1
#     mid_diff = abs(mid_min - mid_max)
#     mid_lever = None
#     if(mid_diff != 0): mid_lever = c_list[sta] * 0.5 / mid_diff
# #    if(mid_lever > min_lever): continue

#     upp_diff = abs(c_list[sta] - mid_max)
#     low_diff = abs(c_list[sta] - mid_min)
#     if(upp_diff != 0): upp_lever = c_list[sta] * 0.5 / upp_diff
#     if(low_diff != 0): low_lever = c_list[sta] * 0.5 / low_diff

#     if(min_num < now_point < max_num): order_position = 7
#     if(max(min_num, now_point, max_num) == now_point): order_position = 1
#     if(min(min_num, now_point, max_num) == now_point): order_position = 2
#     if(min(upp_lever, low_lever) < max_lever):
#         if(order_position == 1): order_position = 3
#         if(order_position == 2): order_position = 4

#     if(order_position != 7) and (min(upp_lever, low_lever) > min_lever): continue
#     mid_per = mid_diff / cal_diff * 100
#     std_per = std_diff / cal_diff * 100
#     print(sym_bol, itv, order_position, round(cal_per, 2))
#     print(len(range_vol), c_list[sta], max_point, round(std_per, 2))
# #    print(c_list[sta], mid_min, mid_max, round(mid_per, 2), round(std_per, 2))
#     print(round(mid_lever, 2), round(upp_lever, 2), round(low_lever, 2), round(point_lever, 2))
# #    reversed_list = c_list[sta:std+1][::-1]
# #    print(sym_bol, reversed_list)
# #    print(sym_bol, vol_list)

#     break
# #-------------------------------------------------------------------------------
#   order_return = [order_position]
#   return(order_return)
# total_results = [0, 0, 0, 0, 0]
# for sym_bol in added_symbols[:30]:
#     order_return = search_calc(sym_bol)
#     print(sym_bol, 'finish')
#     if(order_return[0] == 1): total_results[0] += 1
#     if(order_return[0] == 2): total_results[1] += 1
#     if(order_return[0] == 3): total_results[2] += 1
#     if(order_return[0] == 4): total_results[3] += 1
#     if(order_return[0] == 7): total_results[4] += 1
# #    if(order_return[0] in (1, 2, 3, 4)): total_results[0] = total_results[0] + 1
# #    if(order_return[0] in (1, 2, 3, 4)): total_results[1] = total_results[1] + 1
# print(total_results)
##############################################################################
# #############################################################################
# #bybit api
# from pybit.unified_trading import HTTP
# import pandas as pd
# import time
# from datetime import datetime, timedelta
# import calendar
# import pytz
# import decimal
# import re
# import requests
# import math
# import numpy
# from decimal import Decimal
# import os

# invest_usdt = 2
# retry_num = 3
# check_order_list = []
# ##############################################################################
# ##############################################################################
# kst = pytz.timezone("Asia/Seoul")
# time_str = "2026-07-02,11:30"
# dt = datetime.strptime(time_str, "%Y-%m-%d,%H:%M")
# dt = kst.localize(dt)
# origin_time = int(dt.timestamp() * 1000)
# ##############################################################################
# reset_time = int((int(time.time()) - (7 * 24 * 60 * 60)) * 1000)
# limit_time = int((int(time.time()) - (6 * 24 * 60 * 60)) * 1000)
# final_time = int((int(time.time()) - (5 * 24 * 60 * 60)) * 1000)
# #start_time = int(int(time.time()) * 1000)
# if(origin_time >= reset_time): start_time = origin_time
# else: start_time = reset_time
# ##############################################################################
# ##############################################################################
# chat_id = os.getenv("chat_id")
# order_id = os.getenv("order_id")
# session = HTTP(
#     testnet=False,
#     max_retries=10,
#     retry_delay=15,
#   )
# ##############################################################################
# tickers = session.get_tickers(category="linear")['result']['list']
# time.sleep(1)
# df = pd.DataFrame(tickers)
# df['turnover24h'] = df['turnover24h'].astype(float)
# df['lastPrice'] = df['lastPrice'].astype(float)
# df['price24hPcnt'] = df['price24hPcnt'].astype(float)
# trun_list = df.sort_values('turnover24h', key=lambda x: x.abs(), ascending=False, ignore_index=True)
# trun_symbols = trun_list["symbol"].tolist()
# added_trun = trun_list[(trun_list['lastPrice'] < (invest_usdt * 2))]

# added_symbols1 = added_trun["symbol"].tolist()
# added_symbols2 = added_trun["price24hPcnt"].tolist()
# added_symbols3 = added_trun["turnover24h"].tolist()
# #print(added_symbols1[:30])
# #print(added_symbols3[:30])
# #print(added_symbols2[:30])
# added_symbols = added_symbols1.copy()
# sort_list = df.sort_values('price24hPcnt', key=lambda x: x.abs(), ascending=False, ignore_index=True)
# sort_symbols = sort_list["symbol"].tolist()
# print(len(sort_symbols))
# added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2))]
# added_symbols1 = added_list["symbol"].tolist()
# added_symbols2 = added_list["price24hPcnt"].tolist()
# added_symbols3 = added_list["turnover24h"].tolist()
# #print(added_symbols1[:30])
# #print(added_symbols3[:30])
# #print(added_symbols2[:30])
# #added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2)) & (sort_list['turnover24h'] > 3e7)]
# #  added_list = sort_list[(sort_list['lastPrice'] > 0.01) & (sort_list['lastPrice'] < 2) & (sort_list['turnover24h'] > 3e+07)]
# #  added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2))]
# #added_symbols = added_list["symbol"].tolist()
# #print(added_symbols)
# ##############################################################################
# def search_calc(sym_bol):
#   order_position, check_position = 9, 0
#   cal_result = 0
#   itv_list = [3, 5, 15, 30, 60, 120, 240, 360, 720]
#   for itv in itv_list:
# #-------------------------------------------------------------------------------
#     get_kline=session.get_kline(category="linear",symbol=sym_bol,interval=str(itv),limit=1000)['result']['list']
#     time.sleep(1)
#     kline = pd.DataFrame(get_kline)
#     t_list,o_list,h_list,l_list,c_list,v_list,p_list = [],[],[],[],[],[],[]
#     for i in range(len(kline[0])):
#       t_list.append(int(kline[0][i]))
#       o_list.append(float(kline[1][i]))
#       h_list.append(float(kline[2][i]))
#       l_list.append(float(kline[3][i]))
#       c_list.append(float(kline[4][i]))
#       v_list.append(float(kline[5][i]))
#       p_list.append(float(kline[6][i]))
# #-------------------------------------------------------------------------------
#     max_lever, min_lever, cal_lever, fr_per = 5, 10, 99, 0
#     bk_x_diff, bk_n_diff, std_max_diff = 0, 0, 0
# #    sta = 5
#     sta = int(0 * 3 / itv)
#     max_diff = c_list[sta] * 0.5 / max_lever
#     min_diff = c_list[sta] * 0.5 / min_lever
#     cal_max, cal_min = max(h_list[sta:]), min(l_list[sta:])
#     xnum = h_list[sta:].index(cal_max) + sta
#     nnum = l_list[sta:].index(cal_min) + sta
#     cal_diff = cal_max - cal_min
#     cal_lever = c_list[sta] * 0.5 / cal_diff
#     limit_diff = cal_diff
#     std_list, vol_list1 = [],[]
#     upper_v, lower_v, upper_p, lower_p = 0, 0, 0, 0
#     vol_list, pol_list = [0], [0]
#     upper_v1, lower_v1, upper_p1, lower_p1 = 0, 0, 0, 0
#     vol_list1, pol_list1 = [0], [0]
#     std_list, cr_list, result_list = [], [], []
#     per_diff, per1_diff = 0, 0      
#     i = 0
#     lar_max, lar_min, lar_opn, lar_clo = max(h_list[:100]), min(l_list[:100]), o_list[99], c_list[0]
#     large_v = ((lar_clo - lar_opn) / (lar_max - lar_min)) * sum(v_list[:100])
#     sma_list = []
#     for sma in range(len(v_list[:100])):
#         sma_cal = ((c_list[sma] - o_list[sma]) / (h_list[sma] - l_list[sma])) * v_list[sma]
#         sma_list.append(sma_cal)
#     small_v = sum(sma_list)
#     print(sym_bol, int(large_v), int(small_v), int(large_v - small_v))
#     for std in range(sta,len(t_list)):
#         std_max, std_min = max(h_list[sta:std+1]), min(l_list[sta:std+1])
#         std_diff = std_max - std_min
#         std_x_diff, std_n_diff = abs(c_list[sta] - std_max), abs(c_list[sta] - std_min)
#         std_min_diff, std_max_diff = min(std_n_diff, std_x_diff), max(std_n_diff, std_x_diff)
#         xnum = h_list[sta:].index(std_max) + sta
#         nnum = l_list[sta:].index(std_min) + sta
#         if(std_diff >= (max_diff * 2)): break
#         if(std_diff >= (min_diff * 1)) and (max(xnum, nnum) == std):
#             upper_v, lower_v, upper_p, lower_p = 0, 0, 0, 0
#             check_position = 0
#             cr_list, vol_list, pol_list, tol_list, col_list, fol_list, lol_list, vov_list = [], [0], [0], [0], [0], [0], [0], [0]
#             vew_per_list, tew_per_list = [], []
#             i = 0
#             for vol in range(std-1, sta-1,-1):
#                 if(h_list[vol] != l_list[vol]):
#                     upp_vol = max(c_list[vol], o_list[vol]) - h_list[vol]
#                     mid_vol = c_list[vol] - o_list[vol]
#                     low_vol = min(c_list[vol], o_list[vol]) - l_list[vol]
#                     vol_cal = ((upp_vol + mid_vol + low_vol) / (h_list[vol] - l_list[vol])) * v_list[vol]
#                     vol_list.append(vol_list[i] + vol_cal)
#                     pol_cal = (mid_vol / (h_list[vol] - l_list[vol])) * v_list[vol]
#                     pol_list.append(pol_list[i] + pol_cal)
#                     tol_cal = (((h_list[vol] - o_list[vol]) - (o_list[vol] - l_list[vol])) / (h_list[vol] - l_list[vol])) * v_list[vol]
#                     tol_list.append(tol_list[i] + tol_cal)
#                     vov_cal = (((c_list[vol] - l_list[vol]) - (h_list[vol] - c_list[vol])) / (h_list[vol] - l_list[vol])) * v_list[vol]
#                     vov_list.append(vov_list[i] + vov_cal)
#                     fol_list.append(fol_list[i] + v_list[vol])
#                     col_cal = ((fol_list[-1] - fol_list[0]) * len(fol_list) * 0.5)
#                     col_list.append(col_cal - sum(fol_list))
#                     cr_list.append(c_list[vol])
#                     lol_list.append(cr_list[-1] - min(cr_list))
#                     lol_cal = ((max(cr_list) - min(cr_list)) * len(cr_list) * 0.5)
#                     pop_cal = ((max(pol_list[1:]) - min(pol_list[1:])) * (len(pol_list)-1) * 0.5)
#                     if(pop_cal == 0): pop_per = 100
#                     else: pop_per = sum(pol_list) / pop_cal * 100
#                     if(lol_cal == 0): lol_per = 100
# #                    elif(cr_list[0] > cr_list[-1]): lol_per = ((lol_cal * 2) - sum(lol_list)) / lol_cal * 100
#                     else: lol_per = sum(lol_list) / lol_cal * 100
#                     if(col_cal == 0): col_per = 100
#                     else: col_per = sum(fol_list) / col_cal * 100                        
#                     i = i + 1
#             if(cr_list == []) or (max(cr_list) == min(cr_list)): std_per, std_per1 = 0, 50
#             else:
#                 std_per1= (cr_list[-1] - min(cr_list)) / (max(cr_list) - min(cr_list)) * 100
#                 std_per = (cr_list[-1] - cr_list[0]) / (max(cr_list) - min(cr_list)) * 100
#             vol_list, pol_list, tol_list, vov_list = vol_list[1:], pol_list[1:], tol_list[1:], vov_list[1:]
#             if(vol_list == []) or (max(vol_list) == min(vol_list)): vol_per = 0
#             else: vol_per = (vol_list[-1] - vol_list[1]) / (max(vol_list) - min(vol_list)) * 100
#             if(pol_list == []) or (max(pol_list) == min(pol_list)): pol_per = 0
#             else: pol_per = (pol_list[-1] - pol_list[1]) / (max(pol_list) - min(pol_list)) * 100
#             if(tol_list == []) or (max(tol_list) == min(tol_list)): tol_per = 0
#             else: tol_per = (tol_list[-1] - tol_list[1]) / (max(tol_list) - min(tol_list)) * 100
#             if(vov_list == []) or (max(vov_list) == min(vov_list)): vov_per = 0
#             else: vov_per = (vov_list[-1] - vov_list[1]) / (max(vov_list) - min(vov_list)) * 100
#             if(pol_list == []) or (max(pol_list) == min(pol_list)): vew_per, tew_per = 0, 0
#             else: 
#                 vew_per = (vov_list[-1] - pol_list[1]) / (max(pol_list) - min(pol_list)) * 100
#                 tew_per = (tol_list[-1] - pol_list[1]) / (max(pol_list) - min(pol_list)) * 100
# #            if(max(col_list) == min(col_list)): col_per = 0
# #            else: col_per = (col_list[-1] - col_list[0]) / (max(col_list) - min(col_list)) * 100
#             if(std_max_diff > max_diff): break
# #            if(check_position == 5):
#             if(max(abs(vew_per), abs(tew_per)) < 100) and (min(vew_per, tew_per) > 0): check_position = 1
#             if(max(abs(vew_per), abs(tew_per)) < 100) and (max(vew_per, tew_per) < 0): check_position = 2
#             if(check_position not in (1, 2)): check_position = 3
#             if(check_position in (1, 2, 3)):
#                 c_std_per, c_vol_per, c_tol_per, c_pol_per, c_col_per, c_vov_per = std_per, vol_per, tol_per, pol_per, col_per, vov_per
#                 cr_list_0, cr_list_1 = cr_list[0], cr_list[-1]
#                 order_position = check_position
#                 cal_diff = std_max_diff
#                 limit_diff = cal_diff
#                 cal_lever = c_list[sta] * 0.5 / limit_diff
#                 result_list.append(order_position)
#                 print(sym_bol, itv, order_position, round(vew_per, 2), round(tew_per, 2), std)
# #                print(round(vol_per,2), round(tol_per,2), round(pol_per,2))
# #                break
#     if(order_position in (1, 2, 3, 4, 5, 6)):
#         upp_per = round(5 * abs(c_list[sta] - max(h_list[:sta+1])) / c_list[sta+1], 2)
#         low_per = round(5 * abs(c_list[sta] - min(l_list[:sta+1])) / c_list[sta+1], 2)
# #        xnum = h_list[:sta].index(max(h_list[:sta]))
# #        nnum = l_list[:sta].index(min(l_list[:sta]))
#         if(order_position == 1) and (upp_per > low_per) and (0.5 > low_per) and (0.5 < upp_per): cal_result = 'true'
#         if(order_position == 1) and (upp_per < low_per) and (0.5 < low_per) and (0.5 > upp_per): cal_result = 'fail'
#         if(order_position == 2) and (upp_per < low_per) and (0.5 > upp_per) and (0.5 < low_per): cal_result = 'true'
#         if(order_position == 2) and (upp_per > low_per) and (0.5 < upp_per) and (0.5 > low_per): cal_result = 'fail'
#         print(sym_bol, itv, order_position, round(cal_lever,2))
#         print(round(vew_per, 2), round(tew_per, 2), std)
#         print(round(c_std_per,2), round(c_vol_per,2), round(c_pol_per,2), round(c_tol_per,2), round(c_col_per,2), round(c_vov_per,2))
#         print(c_list[sta], max(h_list[:sta+1]), min(l_list[:sta+1]),c_list[0], upp_per, low_per)
# #        print(sym_bol, itv, order_position, xnum, nnum, 'lol:',round(vol_per,2), round(tol_per,2), round(pol_per,2))
# #        print(cr_list_0, cr_list_1, c_list[0], max(h_list[:sta]), min(l_list[:sta]),len(cr_list))
#     elif(std_max_diff < (max_diff * 1)): continue
#     else: print(sym_bol, itv, order_position)
#     print(sym_bol, result_list)
#     break
# #-------------------------------------------------------------------------------
#   order_return = [order_position, cal_result]
#   return(order_return)
# total_results = [0 ,0]
# for sym_bol in added_symbols[:30]:
#   order_return = search_calc(sym_bol)
#   if(order_return[0] in (1, 2, 3, 4)) and (order_return[1] == 'true'): total_results[0] = total_results[0] + 1
#   if(order_return[0] in (1, 2, 3, 4)) and (order_return[1] == 'fail'): total_results[1] = total_results[1] + 1
# print(total_results)
##############################################################################
# #############################################################################
# # bybit api
# from pybit.unified_trading import HTTP
# import pandas as pd
# import time
# from datetime import datetime, timedelta
# import calendar
# import pytz
# import decimal
# import re
# import requests
# import math
# import numpy
# from decimal import Decimal
# import os

# invest_usdt = 4
# retry_num = 3
# check_order_list = []
# ##############################################################################
# ##############################################################################
# kst = pytz.timezone("Asia/Seoul")
# time_str = "2026-07-02,11:30"
# dt = datetime.strptime(time_str, "%Y-%m-%d,%H:%M")
# dt = kst.localize(dt)
# origin_time = int(dt.timestamp() * 1000)
# ##############################################################################
# reset_time = int((int(time.time()) - (7 * 24 * 60 * 60)) * 1000)
# limit_time = int((int(time.time()) - (6 * 24 * 60 * 60)) * 1000)
# final_time = int((int(time.time()) - (5 * 24 * 60 * 60)) * 1000)
# #start_time = int(int(time.time()) * 1000)
# if(origin_time >= reset_time): start_time = origin_time
# else: start_time = reset_time
# ##############################################################################
# ##############################################################################
# chat_id = os.getenv("chat_id")
# order_id = os.getenv("order_id")
# session = HTTP(
#     testnet=False,
#     max_retries=10,
#     retry_delay=15,
#   )
# ##############################################################################
# tickers = session.get_tickers(category="linear")['result']['list']
# time.sleep(1)
# df = pd.DataFrame(tickers)
# df['turnover24h'] = df['turnover24h'].astype(float)
# df['lastPrice'] = df['lastPrice'].astype(float)
# df['price24hPcnt'] = df['price24hPcnt'].astype(float)
# trun_list = df.sort_values('turnover24h', key=lambda x: x.abs(), ascending=False, ignore_index=True)
# trun_symbols = trun_list["symbol"].tolist()
# added_trun = trun_list[(trun_list['lastPrice'] < (invest_usdt * 2))]

# added_symbols1 = added_trun["symbol"].tolist()
# added_symbols2 = added_trun["price24hPcnt"].tolist()
# added_symbols3 = added_trun["turnover24h"].tolist()
# print(len(added_symbols1))
# #print(added_symbols1[:30])
# #print(added_symbols3[:30])
# #print(added_symbols2[:30])
# added_symbols = added_symbols1.copy()

# #sort_list = df.sort_values('price24hPcnt', key=lambda x: x.abs(), ascending=False, ignore_index=True)
# #sort_symbols = sort_list["symbol"].tolist()
# #print(len(sort_symbols))
# #added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2))]
# #added_symbols1 = added_list["symbol"].tolist()
# #added_symbols2 = added_list["price24hPcnt"].tolist()
# #added_symbols3 = added_list["turnover24h"].tolist()
# #print(added_symbols1[:30])
# #print(added_symbols3[:30])
# #print(added_symbols2[:30])

# #added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2)) & (sort_list['turnover24h'] > 3e7)]
# # added_list = sort_list[(sort_list['lastPrice'] > 0.01) & (sort_list['lastPrice'] < 2) & (sort_list['turnover24h'] > 3e+07)]
# # added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2))]
# #added_symbols = added_list["symbol"].tolist()
# #added_symbols = added_symbols1.copy()

# print(added_symbols[:30])
# #############################################################################
# def search_calc(sym_bol):
#   order_position = 9
#   cal_result = 0
#   itv_list = [3, 5, 15, 30, 60, 120, 240, 360, 720]
#   for itv in itv_list:
# #-------------------------------------------------------------------------------
#     get_kline=session.get_kline(category="linear",symbol=sym_bol,interval=str(itv),limit=1000)['result']['list']
#     time.sleep(1)
#     kline = pd.DataFrame(get_kline)
#     t_list,o_list,h_list,l_list,c_list,v_list,p_list = [],[],[],[],[],[],[]
#     for i in range(len(kline[0])):
#       t_list.append(int(kline[0][i]))
#       o_list.append(float(kline[1][i]))
#       h_list.append(float(kline[2][i]))
#       l_list.append(float(kline[3][i]))
#       c_list.append(float(kline[4][i]))
#       v_list.append(float(kline[5][i]))
#       p_list.append(float(kline[6][i]))
# #-------------------------------------------------------------------------------
#     max_lever, min_lever, cal_lever, fr_per = 5, 10, 99, 0
#     bk_x_diff, bk_n_diff, std_max_diff = 0, 0, 0
#     sta = 1
#     max_diff = c_list[sta] * 0.5 / max_lever
#     min_diff = c_list[sta] * 0.5 / min_lever
#     cal_max, cal_min = max(c_list[sta:]), min(c_list[sta:])
#     xnum = c_list[sta:].index(cal_max) + sta
#     nnum = c_list[sta:].index(cal_min) + sta
#     cal_diff = cal_max - cal_min
#     cal_lever = c_list[sta] * 0.5 / cal_diff
#     cal_per = cal_diff / max_diff * 100
#     print(sym_bol,itv,round(cal_lever, 2), round(cal_per, 2))
#     limit_diff = cal_diff
#     std_list, vol_list1 = [],[]
#     std_num = 0
#     for std in range(sta,len(t_list)):
#         std_max, std_min = max(c_list[sta:std+1]), min(c_list[sta:std+1])
#         std_diff = std_max - std_min
#         std_x_diff, std_n_diff = abs(c_list[sta] - std_max), abs(c_list[sta] - std_min)
#         std_min_diff, std_max_diff = min(std_n_diff, std_x_diff), max(std_n_diff, std_x_diff)
#         xnum = c_list[sta:].index(std_max) + sta
#         nnum = c_list[sta:].index(std_min) + sta
# #        if(std_max_diff >= (max_diff * 1)) and (h_list[std] >= c_list[sta] >= l_list[std]):
#         if(std_max_diff >= (max_diff * 1)):
#             std_num = 1
#             break
# #    if(cal_diff > (max_diff * 2)): break
# #    if(std_num != 1): continue
#     upper_v, lower_v, upper_p, lower_p = 0, 0, 0, 0
#     check_position = 0
#     cr_list, vol_list1, pol_list1, tol_list1, col_list, fol_list, lol_list, vov_list1 = [], [0], [0], [0], [0], [0], [0], [0]
#     pol_per_list, tol_per_list, vol_per_list, cr_per_list, vov_per_list, vew_per_list, tew_per_list = [], [], [], [], [], [], []
#     vol_list, pol_list, tol_list, vov_list = [], [], [], []
#     i = 0
# #    for vol in range(std-1, sta-1,-1):
#     for vol in range(len(t_list)-1, sta-1,-1):
#         if(h_list[vol] != l_list[vol]):
#             upp_vol = max(c_list[vol], o_list[vol]) - h_list[vol]
#             mid_vol = c_list[vol] - o_list[vol]
#             low_vol = min(c_list[vol], o_list[vol]) - l_list[vol]
#             vol_cal = ((upp_vol + mid_vol + low_vol) / (h_list[vol] - l_list[vol])) * v_list[vol]
#             vol_list1.append(vol_list1[i] + int(vol_cal))
#             pol_cal = (mid_vol / (h_list[vol] - l_list[vol])) * v_list[vol]
#             pol_list1.append(pol_list1[i] + pol_cal)
#             tol_cal = (((h_list[vol] - o_list[vol]) - (o_list[vol] - l_list[vol])) / (h_list[vol] - l_list[vol])) * v_list[vol]
#             tol_list1.append(tol_list1[i] + int(tol_cal))
#             vov_cal = (((c_list[vol] - l_list[vol]) - (h_list[vol] - c_list[vol])) / (h_list[vol] - l_list[vol])) * v_list[vol]
#             vov_list1.append(vov_list1[i] + int(vov_cal))
#             fol_list.append(fol_list[i] + v_list[vol])
#             col_cal = ((fol_list[-1] - fol_list[0]) * len(fol_list) * 0.5)
#             col_list.append(col_cal - sum(fol_list))
#             cr_list.append(c_list[vol])
#             lol_list.append(cr_list[-1] - min(cr_list))
#             lol_cal = ((max(cr_list) - min(cr_list)) * len(cr_list) * 0.5)
#             pop_cal = ((max(pol_list1[1:]) - min(pol_list1[1:])) * (len(pol_list1)-1) * 0.5)
#             if(pop_cal == 0): pop_per = 100
#             else: pop_per = sum(pol_list) / pop_cal * 100
#             if(lol_cal == 0): lol_per = 100
# #                    elif(cr_list[0] > cr_list[-1]): lol_per = ((lol_cal * 2) - sum(lol_list)) / lol_cal * 100
#             else: lol_per = sum(lol_list) / lol_cal * 100
#             if(col_cal == 0): col_per = 100
#             else: col_per = sum(fol_list) / col_cal * 100
#             if(max(cr_list) == min(cr_list)): std_per = 0
#             else: std_per = (cr_list[-1] - cr_list[0]) / (max(cr_list) - min(cr_list)) * 100
# #            if(max(vol_list) == min(vol_list)): vol_per = 0
# #            else: vol_per = (vol_list[-1] - vol_list[0]) / (max(vol_list) - min(vol_list)) * 100
# #            if(max(pol_list) == min(pol_list)): pol_per = 0
# #            else: pol_per = (pol_list[-1] - pol_list[0]) / (max(pol_list) - min(pol_list)) * 100
# #            if(max(tol_list) == min(tol_list)): tol_per = 0
# #            else: tol_per = (tol_list[-1] - tol_list[0]) / (max(tol_list) - min(tol_list)) * 100
#             vol_list.append(vol_list1[-1]), pol_list.append(pol_list1[-1]), tol_list.append(tol_list1[-1]), vov_list.append(vov_list1[-1])
#             if(vol_list1 == []) or (max(vol_list) == min(vol_list)): vol_per = 0
#             else: vol_per = (vol_list[-1] - vol_list[1]) / (max(vol_list) - min(vol_list)) * 100
#             if(pol_list == []) or (max(pol_list) == min(pol_list)): pol_per = 0
#             else: pol_per = (pol_list[-1] - pol_list[1]) / (max(pol_list) - min(pol_list)) * 100
#             if(tol_list == []) or (max(tol_list) == min(tol_list)): tol_per = 0
#             else: tol_per = (tol_list[-1] - tol_list[1]) / (max(tol_list) - min(tol_list)) * 100
#             if(vov_list == []) or (max(vov_list) == min(vov_list)): vov_per = 0
#             else: vov_per = (vov_list[-1] - vov_list[1]) / (max(vov_list) - min(vov_list)) * 100
#             if(pol_list == []) or (max(pol_list) == min(pol_list)): vew_per, tew_per = 0, 0
#             else: 
#                 vew_per = (vov_list[-1] - pol_list[1]) / (max(pol_list) - min(pol_list)) * 100
#                 tew_per = (tol_list[-1] - pol_list[1]) / (max(pol_list) - min(pol_list)) * 100
#             cr_per_list.append(round(std_per,2))
#             vol_per_list.append(round(vol_per,2))
#             pol_per_list.append(round(pol_per,2))
#             tol_per_list.append(round(tol_per,2))
#             vov_per_list.append(round(vov_per,2))
#             vew_per_list.append(round(vew_per,2))
#             tew_per_list.append(round(tew_per,2))
#             i = i + 1
#     std_per1 = (cr_list[-1] - min(cr_list)) / (max(cr_list) - min(cr_list)) * 100
#     vol_per1 = (vol_list[-1] - min(vol_list)) / (max(vol_list) - min(vol_list)) * 100
# #    print(sym_bol, itv, order_position, round(cal_lever,2))
# #    print(round(c_std_per,2), round(c_vol_per,2), round(c_std_per1,2), round(c_vol_per1,2))
# #    print(c_list[sta], max(h_list[:sta]), min(l_list[:sta]),c_list[0], upp_per, low_per)
# #    print(sym_bol, cr_list)
# #    print(sym_bol, vov_list)
# #    print(sym_bol, tol_list)
# #    print(sym_bol, vov_per_list)
# #    print(sym_bol, tol_per_list)
# #    print(sym_bol, vew_per_list)
# #    print(sym_bol, tew_per_list)
#     print(round(vew_per, 2), round(tew_per, 2))
#     if(cal_diff < (min_diff * 1)): continue      
#     break
# #-------------------------------------------------------------------------------
#   order_return = [order_position, cal_result]
#   return(order_return)
# total_results = [0 ,0]
# for sym_bol in added_symbols[:30]:
#   order_return = search_calc(sym_bol)
#   if(order_return[0] in (1, 2, 3, 4)) and (order_return[1] == 'true'): total_results[0] = total_results[0] + 1
#   if(order_return[0] in (1, 2, 3, 4)) and (order_return[1] == 'fail'): total_results[1] = total_results[1] + 1
# print(total_results)
# ##############################################################################
# ##############################################################################
# #bybit api
# from pybit.unified_trading import HTTP
# import pandas as pd
# import time
# from datetime import datetime, timedelta
# import calendar
# import pytz
# import decimal
# import re
# import requests
# import math
# import numpy
# from decimal import Decimal
# import os

# invest_usdt = 4
# retry_num = 3
# check_order_list = []
# ##############################################################################
# ##############################################################################
# kst = pytz.timezone("Asia/Seoul")
# time_str = "2026-07-02,11:30"
# dt = datetime.strptime(time_str, "%Y-%m-%d,%H:%M")
# dt = kst.localize(dt)
# origin_time = int(dt.timestamp() * 1000)
# ##############################################################################
# reset_time = int((int(time.time()) - (7 * 24 * 60 * 60)) * 1000)
# limit_time = int((int(time.time()) - (6 * 24 * 60 * 60)) * 1000)
# final_time = int((int(time.time()) - (5 * 24 * 60 * 60)) * 1000)
# #start_time = int(int(time.time()) * 1000)
# if(origin_time >= reset_time): start_time = origin_time
# else: start_time = reset_time
# ##############################################################################
# ##############################################################################
# chat_id = os.getenv("chat_id")
# order_id = os.getenv("order_id")
# session = HTTP(
#     testnet=False,
#     max_retries=10,
#     retry_delay=15,
#   )
# ##############################################################################
# tickers = session.get_tickers(category="linear")['result']['list']
# time.sleep(1)
# df = pd.DataFrame(tickers)
# df['turnover24h'] = df['turnover24h'].astype(float)
# df['lastPrice'] = df['lastPrice'].astype(float)
# df['price24hPcnt'] = df['price24hPcnt'].astype(float)
# trun_list = df.sort_values('turnover24h', key=lambda x: x.abs(), ascending=False, ignore_index=True)
# trun_symbols = trun_list["symbol"].tolist()
# added_trun = trun_list[(trun_list['lastPrice'] < (invest_usdt * 2))]

# added_symbols1 = added_trun["symbol"].tolist()
# added_symbols2 = added_trun["price24hPcnt"].tolist()
# added_symbols3 = added_trun["turnover24h"].tolist()
# #print(added_symbols1[:30])
# #print(added_symbols3[:30])
# #print(added_symbols2[:30])
# added_symbols = added_symbols1.copy()
# sort_list = df.sort_values('price24hPcnt', key=lambda x: x.abs(), ascending=False, ignore_index=True)
# sort_symbols = sort_list["symbol"].tolist()
# print(len(sort_symbols))
# added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2))]
# added_symbols1 = added_list["symbol"].tolist()
# added_symbols2 = added_list["price24hPcnt"].tolist()
# added_symbols3 = added_list["turnover24h"].tolist()
# #print(added_symbols1[:30])
# #print(added_symbols3[:30])
# #print(added_symbols2[:30])
# #added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2)) & (sort_list['turnover24h'] > 3e7)]
# #  added_list = sort_list[(sort_list['lastPrice'] > 0.01) & (sort_list['lastPrice'] < 2) & (sort_list['turnover24h'] > 3e+07)]
# #  added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2))]
# #added_symbols = added_list["symbol"].tolist()
# #print(added_symbols)
# ##############################################################################
# def search_calc(sym_bol):
#   order_position = 9
#   cal_result = 0
#   itv_list = [3, 5, 15, 30, 60, 120, 240, 360, 720]
#   for itv in itv_list:
# #-------------------------------------------------------------------------------
#     get_kline=session.get_kline(category="linear",symbol=sym_bol,interval=str(itv),limit=1000)['result']['list']
#     time.sleep(1)
#     kline = pd.DataFrame(get_kline)
#     t_list,o_list,h_list,l_list,c_list,v_list,p_list = [],[],[],[],[],[],[]
#     for i in range(len(kline[0])):
#       t_list.append(int(kline[0][i]))
#       o_list.append(float(kline[1][i]))
#       h_list.append(float(kline[2][i]))
#       l_list.append(float(kline[3][i]))
#       c_list.append(float(kline[4][i]))
#       v_list.append(float(kline[5][i]))
#       p_list.append(float(kline[6][i]))
# #-------------------------------------------------------------------------------
#     max_lever, min_lever, cal_lever, fr_per = 5, 10, 99, 0
#     bk_x_diff, bk_n_diff, std_max_diff = 0, 0, 0
#     sta = 1
#     max_diff = c_list[sta] * 0.5 / max_lever
#     min_diff = c_list[sta] * 0.5 / min_lever
#     cal_max, cal_min = max(c_list[sta:]), min(c_list[sta:])
#     xnum = c_list[sta:].index(cal_max) + sta
#     nnum = c_list[sta:].index(cal_min) + sta
#     cal_diff = cal_max - cal_min
#     cal_lever = c_list[sta] * 0.5 / cal_diff
#     limit_diff = cal_diff
#     std_list, vol_list1 = [],[]
#     upper_v, lower_v, upper_p, lower_p = 0, 0, 0, 0
#     vol_list, pol_list = [0], [0]
#     upper_v1, lower_v1, upper_p1, lower_p1 = 0, 0, 0, 0
#     vol_list1, pol_list1 = [0], [0]
#     std_list, cr_list = [], []
#     per_diff, per1_diff = 0, 0      
#     i = 0
#     upper_v, lower_v, upper_p, lower_p = 0, 0, 0, 0
#     check_position = 0
#     vol_list, pol_list = [0], [0]
#     i = 0
#     for vol in range(len(t_list)-1, sta-1,-1):
#                 if(h_list[vol] != l_list[vol]):
#                     upp_vol = max(c_list[vol], o_list[vol]) - h_list[vol]
#                     mid_vol = c_list[vol] - o_list[vol]
#                     low_vol = min(c_list[vol], o_list[vol]) - l_list[vol]
#                     vol_cal = ((upp_vol + mid_vol + low_vol) / (h_list[vol] - l_list[vol])) * v_list[vol]
#                     vol_list.append(vol_list[i] + vol_cal)
#                     pol_cal = (mid_vol / (h_list[vol] - l_list[vol])) * v_list[vol]
#                     pol_list.append(pol_list[i] + pol_cal)
#                     cr_list.append(c_list[vol])
#                     i = i + 1
#     std_per = (cr_list[-1] - min(cr_list)) / (max(cr_list) - min(c_list)) * 100
#     vol_per = (vol_list[-1] - min(vol_list)) / (max(vol_list) - min(vol_list)) * 100
#     std_per1 = (cr_list[-1] - cr_list[0]) / (max(cr_list) - min(cr_list)) * 100
#     vol_per1 = (vol_list[-1] - vol_list[0]) / (max(vol_list) - min(vol_list)) * 100
# #    print(sym_bol, itv, order_position, round(cal_lever,2))
# #    print(round(c_std_per,2), round(c_vol_per,2), round(c_std_per1,2), round(c_vol_per1,2))
# #    print(c_list[sta], max(h_list[:sta]), min(l_list[:sta]),c_list[0], upp_per, low_per)
#     print(sym_bol, cr_list)
#     print(sym_bol, vol_list)
#     print(sym_bol, pol_list)
#     break
# #-------------------------------------------------------------------------------
#   order_return = [order_position, cal_result]
#   return(order_return)
# total_results = [0 ,0]
# for sym_bol in added_symbols[:30]:
#   order_return = search_calc(sym_bol)
#   if(order_return[0] in (1, 2, 3, 4)) and (order_return[1] == 'true'): total_results[0] = total_results[0] + 1
#   if(order_return[0] in (1, 2, 3, 4)) and (order_return[1] == 'fail'): total_results[1] = total_results[1] + 1
# print(total_results)
##############################################################################
#bybit api
# from pybit.unified_trading import HTTP
# import pandas as pd
# import time
# from datetime import datetime, timedelta
# import calendar
# import pytz
# import decimal
# import re
# import requests
# import math
# import numpy
# from decimal import Decimal
# import os

# invest_usdt = 4
# retry_num = 3
# check_order_list = []
# ##############################################################################
# ##############################################################################
# kst = pytz.timezone("Asia/Seoul")
# time_str = "2026-07-02,11:30"
# dt = datetime.strptime(time_str, "%Y-%m-%d,%H:%M")
# dt = kst.localize(dt)
# origin_time = int(dt.timestamp() * 1000)
# ##############################################################################
# reset_time = int((int(time.time()) - (7 * 24 * 60 * 60)) * 1000)
# limit_time = int((int(time.time()) - (6 * 24 * 60 * 60)) * 1000)
# final_time = int((int(time.time()) - (5 * 24 * 60 * 60)) * 1000)
# #start_time = int(int(time.time()) * 1000)
# if(origin_time >= reset_time): start_time = origin_time
# else: start_time = reset_time
# ##############################################################################
# ##############################################################################
# chat_id = os.getenv("chat_id")
# order_id = os.getenv("order_id")
# session = HTTP(
#     testnet=False,
#     max_retries=10,
#     retry_delay=15,
#   )
# ##############################################################################
# tickers = session.get_tickers(category="linear")['result']['list']
# time.sleep(1)
# df = pd.DataFrame(tickers)
# df['turnover24h'] = df['turnover24h'].astype(float)
# df['lastPrice'] = df['lastPrice'].astype(float)
# df['price24hPcnt'] = df['price24hPcnt'].astype(float)
# trun_list = df.sort_values('turnover24h', key=lambda x: x.abs(), ascending=False, ignore_index=True)
# trun_symbols = trun_list["symbol"].tolist()
# added_trun = trun_list[(trun_list['lastPrice'] < (invest_usdt * 2))]

# added_symbols1 = added_trun["symbol"].tolist()
# added_symbols2 = added_trun["price24hPcnt"].tolist()
# added_symbols3 = added_trun["turnover24h"].tolist()
# #print(added_symbols1[:30])
# #print(added_symbols3[:30])
# #print(added_symbols2[:30])
# added_symbols = added_symbols1.copy()
# sort_list = df.sort_values('price24hPcnt', key=lambda x: x.abs(), ascending=False, ignore_index=True)
# sort_symbols = sort_list["symbol"].tolist()
# print(len(sort_symbols))
# added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2))]
# added_symbols1 = added_list["symbol"].tolist()
# added_symbols2 = added_list["price24hPcnt"].tolist()
# added_symbols3 = added_list["turnover24h"].tolist()
# #print(added_symbols1[:30])
# #print(added_symbols3[:30])
# #print(added_symbols2[:30])
# #added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2)) & (sort_list['turnover24h'] > 3e7)]
# #  added_list = sort_list[(sort_list['lastPrice'] > 0.01) & (sort_list['lastPrice'] < 2) & (sort_list['turnover24h'] > 3e+07)]
# #  added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2))]
# #added_symbols = added_list["symbol"].tolist()
# #print(added_symbols)
# ##############################################################################
# def search_calc(sym_bol):
#   order_position = 9
#   cal_result = 0
#   itv_list = [3, 5, 15, 30, 60, 120, 240, 360, 720]
#   for itv in itv_list:
# #-------------------------------------------------------------------------------
#     get_kline=session.get_kline(category="linear",symbol=sym_bol,interval=str(itv),limit=1000)['result']['list']
#     time.sleep(1)
#     kline = pd.DataFrame(get_kline)
#     t_list,o_list,h_list,l_list,c_list,v_list,p_list = [],[],[],[],[],[],[]
#     for i in range(len(kline[0])):
#       t_list.append(int(kline[0][i]))
#       o_list.append(float(kline[1][i]))
#       h_list.append(float(kline[2][i]))
#       l_list.append(float(kline[3][i]))
#       c_list.append(float(kline[4][i]))
#       v_list.append(float(kline[5][i]))
#       p_list.append(float(kline[6][i]))
# #-------------------------------------------------------------------------------
#     max_lever, min_lever, cal_lever, fr_per = 5, 10, 99, 0
#     bk_x_diff, bk_n_diff, std_max_diff = 0, 0, 0
#     sta = 200
#     max_diff = c_list[sta] * 0.5 / max_lever
#     min_diff = c_list[sta] * 0.5 / min_lever
#     cal_max, cal_min = max(c_list[sta:]), min(c_list[sta:])
#     xnum = c_list[sta:].index(cal_max) + sta
#     nnum = c_list[sta:].index(cal_min) + sta
#     cal_diff = cal_max - cal_min
#     cal_lever = c_list[sta] * 0.5 / cal_diff
#     limit_diff = cal_diff
#     for std in range(sta,len(t_list)):
#         std_max, std_min = max(c_list[sta:std+1]), min(c_list[sta:std+1])
#         std_diff = std_max - std_min
#         std_x_diff, std_n_diff = abs(c_list[sta] - std_max), abs(c_list[sta] - std_min)
#         std_min_diff, std_max_diff = min(std_n_diff, std_x_diff), max(std_n_diff, std_x_diff)
#         xnum = c_list[sta:].index(std_max) + sta
#         nnum = c_list[sta:].index(std_min) + sta
#         if(std_diff >= (max_diff * 2)): break
#         if(std_diff >= (min_diff * 2)):
#             upper_v, lower_v, upper_p, lower_p = 0, 0, 0, 0
#             vol_list, pol_list = [0], [0]
#             i = 0
#             for vol in range(std, sta-1,-1):
#                 if(h_list[vol] != l_list[vol]):
#                     vol_cal = ((c_list[vol] - o_list[vol]) / (h_list[vol] - l_list[vol])) * v_list[vol]
#                     pol_cal = ((c_list[vol] - o_list[vol]) / (h_list[vol] - l_list[vol])) * p_list[vol]
#                     if(vol_cal > 0): upper_v = upper_v + vol_cal
#                     if(vol_cal < 0): lower_v = lower_v + vol_cal
#                     if(pol_cal > 0): upper_p = upper_p + pol_cal
#                     if(pol_cal < 0): lower_p = lower_p + pol_cal
#                     vol_list.append(vol_list[i] + vol_cal)
#                     pol_list.append(vol_list[i] + pol_cal)
#                     i = i + 1
#             if(vol_list[-1] >= 0) and (vol_list[-2] <= 0): order_position = 5
#             if(pol_list[-1] >= 0) and (pol_list[-2] <= 0): order_position = 5
#             if(vol_list[-1] <= 0) and (vol_list[-2] >= 0): order_position = 5
#             if(pol_list[-1] <= 0) and (pol_list[-2] >= 0): order_position = 5
#             vol_diff = max(vol_list) - min(vol_list)
#             pol_diff = max(pol_list) - min(pol_list)
#             vol_max, pol_max = max(vol_list), max(pol_list)
#             vol_min, pol_min = min(vol_list), min(pol_list)
#             if(max(vol_list) == min(vol_list)): vol_list_per = 0
#             else: vol_list_per = (vol_list[-1] - min(vol_list)) / (max(vol_list) - min(vol_list)) * 100
#             if(max(pol_list) == min(pol_list)): pol_list_per = 0
#             else: pol_list_per = (pol_list[-1] - min(pol_list)) / (max(pol_list) - min(pol_list)) * 100
#             if(lower_v == 0): vol_per = 0
#             else: vol_per = (upper_v / abs(lower_v)) * 100
#             if(lower_p == 0): pol_per = 0
#             else: pol_per = (upper_p / abs(lower_p)) * 100
#             if(std_diff == 0): std_per = 0
#             else: std_per = ((c_list[sta] - std_min) / std_diff) * 100
#             xnum = c_list[sta:].index(std_max) + sta
#             nnum = c_list[sta:].index(std_min) + sta
#             v_xnum = vol_list.index(vol_max)
#             v_nnum = vol_list.index(vol_min)
#             p_xnum = pol_list.index(pol_max)
#             p_nnum = pol_list.index(pol_min)
#             if(order_position == 5):
#                 if(max(std_per, vol_list_per, pol_list_per) < 50): order_position = 2
#                 if(max(std_per, vol_list_per, pol_list_per) > 50): order_position = 1
#             if(std_diff >= (max_diff * 2)): order_position = 5
#             if(order_position in (1, 2, 3, 4, 5)): break
#     if(order_position not in (1, 2, 5)) and (std_diff < (max_diff * 2)): continue        
#     cal_diff = std_max_diff
#     cal_lever = c_list[sta] * 0.5 / cal_diff
#     limit_diff = cal_diff
#     if(cal_diff > max_diff): limit_diff = max_diff
#     break
#   if(order_position in (0, 9, 5)): print(sym_bol, itv, order_position)
#   else:
#         print(sym_bol, itv, round(std_per, 1), round(vol_list_per, 1), round(pol_list_per, 1), round(vol_per, 1), round(pol_per, 1))
#         print(sym_bol, itv, order_position, v_xnum, v_nnum, p_xnum, p_nnum)
#         upper_v, lower_v, upper_p, lower_p = 0, 0, 0, 0
#         vol_list, pol_list = [0], [0]
#         i = 0
#         for vol in range(std, -1,-1):
#             if(h_list[vol] != l_list[vol]):
#                 vol_cal = ((c_list[vol] - o_list[vol]) / (h_list[vol] - l_list[vol])) * v_list[vol]
#                 pol_cal = ((c_list[vol] - o_list[vol]) / (h_list[vol] - l_list[vol])) * p_list[vol]
#                 if(vol_cal > 0): upper_v = upper_v + vol_cal
#                 if(vol_cal < 0): lower_v = lower_v + vol_cal
#                 if(pol_cal > 0): upper_p = upper_p + pol_cal
#                 if(pol_cal < 0): lower_p = lower_p + pol_cal                
#                 vol_list.append(vol_list[i] + vol_cal)
#                 pol_list.append(vol_list[i] + pol_cal)
#                 i = i + 1
#         if(max(vol_list) == min(vol_list)): vol_list_per = 0
#         else: vol_list_per = (vol_list[-1] - vol_min) / vol_diff * 100
#         if(max(pol_list) == min(pol_list)): pol_list_per = 0
#         else: pol_list_per = (pol_list[-1] - pol_min) / pol_diff * 100
# #        std_max, std_min = max(h_list[:std+1]), min(l_list[:std+1])
# #        std_diff = std_max - std_min
#         if(std_diff == 0): std_per = 0
#         else: std_per = ((c_list[0] - std_min) / std_diff) * 100
#         if(lower_v == 0): vol_per = 0
#         else: vol_per = (upper_v / abs(lower_v)) * 100
#         if(lower_p == 0): pol_per = 0
#         else: pol_per = (upper_p / abs(lower_p)) * 100
#         print(sym_bol, itv, round(std_per, 1), round(vol_list_per, 1), round(pol_list_per, 1), round(vol_per, 1), round(pol_per, 1))

#         new_max, new_min = max(h_list[:sta]), min(l_list[:sta])
#         low_diff, upp_diff = abs(new_min - c_list[sta]), abs(new_max - c_list[sta])
#         low_per, upp_per = round(cal_lever * low_diff / c_list[sta], 2), round(cal_lever * upp_diff / c_list[sta], 2)      
#         if(max(vol_list) == min(vol_list)): vol_list_per = 0
#         else: vol_list_per = (vol_list[-1] - min(vol_list)) / (max(vol_list) - min(vol_list)) * 100
#         if(max(pol_list) == min(pol_list)): pol_list_per = 0
#         else: pol_list_per = (pol_list[-1] - min(pol_list)) / (max(pol_list) - min(pol_list)) * 100
#         std_max, std_min = max(h_list[:std+1]), min(l_list[:std+1])
#         std_diff = std_max - std_min
#         if(std_diff == 0): std_per = 0
#         else: std_per = ((c_list[0] - std_min) / std_diff) * 100
#         print(sym_bol, itv, round(std_per, 1), round(vol_list_per, 1), round(pol_list_per, 1), round(vol_per, 1), round(pol_per, 1))
#         print(c_list[sta], new_max, new_min, c_list[0], upp_per, low_per)
#         if(order_position in (1, 3)):
#             if(upp_per > low_per): cal_result = 'true'
#             else: cal_result = 'fail'
#         if(order_position in (2, 4)):
#             if(upp_per < low_per): cal_result = 'true'
#             else: cal_result = 'fail'
#         print(order_position, cal_result)
# #-------------------------------------------------------------------------------
#   order_return = [order_position, cal_result]
#   return(order_return)
# total_results = [0 ,0]
# for sym_bol in added_symbols[:30]:
#   order_return = search_calc(sym_bol)
#   if(order_return[0] in (1, 2, 3, 4)) and (order_return[1] == 'true'): total_results[0] = total_results[0] + 1
#   if(order_return[0] in (1, 2, 3, 4)) and (order_return[1] == 'fail'): total_results[1] = total_results[1] + 1
# print(total_results)
##############################################################################
#bybit api
# from pybit.unified_trading import HTTP
# import pandas as pd
# import time
# from datetime import datetime, timedelta
# import calendar
# import pytz
# import decimal
# import re
# import requests
# import math
# import numpy
# from decimal import Decimal
# import os

# invest_usdt = 4
# retry_num = 3
# check_order_list = []
# ##############################################################################
# ##############################################################################
# kst = pytz.timezone("Asia/Seoul")
# time_str = "2026-07-02,11:30"
# dt = datetime.strptime(time_str, "%Y-%m-%d,%H:%M")
# dt = kst.localize(dt)
# origin_time = int(dt.timestamp() * 1000)
# ##############################################################################
# reset_time = int((int(time.time()) - (7 * 24 * 60 * 60)) * 1000)
# limit_time = int((int(time.time()) - (6 * 24 * 60 * 60)) * 1000)
# final_time = int((int(time.time()) - (5 * 24 * 60 * 60)) * 1000)
# #start_time = int(int(time.time()) * 1000)
# if(origin_time >= reset_time): start_time = origin_time
# else: start_time = reset_time
# ##############################################################################
# ##############################################################################
# chat_id = os.getenv("chat_id")
# order_id = os.getenv("order_id")
# session = HTTP(
#     testnet=False,
#     max_retries=10,
#     retry_delay=15,
#   )
# ##############################################################################
# tickers = session.get_tickers(category="linear")['result']['list']
# time.sleep(1)
# df = pd.DataFrame(tickers)
# df['turnover24h'] = df['turnover24h'].astype(float)
# df['lastPrice'] = df['lastPrice'].astype(float)
# df['price24hPcnt'] = df['price24hPcnt'].astype(float)
# trun_list = df.sort_values('turnover24h', key=lambda x: x.abs(), ascending=False, ignore_index=True)
# trun_symbols = trun_list["symbol"].tolist()
# added_trun = trun_list[(trun_list['lastPrice'] < (invest_usdt * 2))]

# added_symbols1 = added_trun["symbol"].tolist()
# added_symbols2 = added_trun["price24hPcnt"].tolist()
# added_symbols3 = added_trun["turnover24h"].tolist()
# #print(added_symbols1[:30])
# #print(added_symbols3[:30])
# #print(added_symbols2[:30])
# added_symbols = added_symbols1.copy()
# sort_list = df.sort_values('price24hPcnt', key=lambda x: x.abs(), ascending=False, ignore_index=True)
# sort_symbols = sort_list["symbol"].tolist()
# print(len(sort_symbols))
# added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2))]
# added_symbols1 = added_list["symbol"].tolist()
# added_symbols2 = added_list["price24hPcnt"].tolist()
# added_symbols3 = added_list["turnover24h"].tolist()
# #print(added_symbols1[:30])
# #print(added_symbols3[:30])
# #print(added_symbols2[:30])
# #added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2)) & (sort_list['turnover24h'] > 3e7)]
# #  added_list = sort_list[(sort_list['lastPrice'] > 0.01) & (sort_list['lastPrice'] < 2) & (sort_list['turnover24h'] > 3e+07)]
# #  added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2))]
# #added_symbols = added_list["symbol"].tolist()
# #print(added_symbols)
# ##############################################################################
# def search_calc(sym_bol):
#   order_position = 9
#   cal_result = 0
#   itv_list = [3, 5, 15, 30, 60, 120, 240, 360, 720]
#   for itv in itv_list:
# #-------------------------------------------------------------------------------
#     get_kline=session.get_kline(category="linear",symbol=sym_bol,interval=str(itv),limit=1000)['result']['list']
#     time.sleep(1)
#     kline = pd.DataFrame(get_kline)
#     t_list,o_list,h_list,l_list,c_list,v_list,p_list = [],[],[],[],[],[],[]
#     for i in range(len(kline[0])):
#       t_list.append(int(kline[0][i]))
#       o_list.append(float(kline[1][i]))
#       h_list.append(float(kline[2][i]))
#       l_list.append(float(kline[3][i]))
#       c_list.append(float(kline[4][i]))
#       v_list.append(float(kline[5][i]))
#       p_list.append(float(kline[6][i]))
# #-------------------------------------------------------------------------------
#     max_lever, min_lever, cal_lever, fr_per = 5, 10, 99, 0
#     bk_x_diff, bk_n_diff, std_max_diff = 0, 0, 0
#     sta = 200
#     max_diff = c_list[sta] * 0.5 / max_lever
#     min_diff = c_list[sta] * 0.5 / min_lever
#     cal_max, cal_min = max(c_list[sta:]), min(c_list[sta:])
#     xnum = c_list[sta:].index(cal_max) + sta
#     nnum = c_list[sta:].index(cal_min) + sta
#     cal_diff = cal_max - cal_min
#     cal_lever = c_list[sta] * 0.5 / cal_diff
#     limit_diff = cal_diff
#     for std in range(sta,len(t_list)):
#         if(h_list[std] >= c_list[sta] >= l_list[std]):
#             std_max, std_min = max(c_list[sta:std+1]), min(c_list[sta:std+1])
#             std_diff = std_max - std_min
#             std_x_diff, std_n_diff = abs(c_list[sta] - std_max), abs(c_list[sta] - std_min)
#             std_min_diff, std_max_diff = min(std_n_diff, std_x_diff), max(std_n_diff, std_x_diff)
#             xnum = c_list[sta:].index(std_max) + sta
#             nnum = c_list[sta:].index(std_min) + sta
#             if(std_diff >= (min_diff * 2)) and (std not in (xnum, nnum)):
# #                for bk in range(std,len(t_list)):
# #                    bk_max, bk_min = max(h_list[std:bk+1]), min(l_list[std:bk+1])
# #                    bk_x_diff, bk_n_diff = abs(c_list[std] - bk_max), abs(c_list[std] - bk_min)
# #                    bx_num = h_list[std:].index(bk_max) + std
# #                    bn_num = l_list[std:].index(bk_min) + std
# #                    if(max(bk_x_diff, bk_n_diff) >= std_max_diff): break
#                 upper_v, lower_v, upper_p, lower_p = 0, 0, 0, 0
#                 vol_list, pol_list = [0], [0]
#                 i = 0
#                 for vol in range(std, sta-1,-1):
#                     if(h_list[vol] != l_list[vol]):
#                         vol_cal = ((c_list[vol] - o_list[vol]) / (h_list[vol] - l_list[vol])) * v_list[vol]
#                         pol_cal = ((c_list[vol] - o_list[vol]) / (h_list[vol] - l_list[vol])) * p_list[vol]
#                         if(vol_cal > 0): upper_v = upper_v + vol_cal
#                         if(vol_cal < 0): lower_v = lower_v + vol_cal
#                         if(pol_cal > 0): upper_p = upper_p + pol_cal
#                         if(pol_cal < 0): lower_p = lower_p + pol_cal
#                         vol_list.append(vol_list[i] + vol_cal)
#                         pol_list.append(vol_list[i] + pol_cal)
#                         i = i + 1
#                 vol_diff = max(vol_list) - min(vol_list)
#                 pol_diff = max(pol_list) - min(pol_list)
#                 vol_min, pol_min = min(vol_list), min(pol_list)
#                 if(max(vol_list) == min(vol_list)): vol_list_per = 0
#                 else: vol_list_per = (vol_list[-1] - min(vol_list)) / (max(vol_list) - min(vol_list)) * 100
#                 if(max(pol_list) == min(pol_list)): pol_list_per = 0
#                 else: pol_list_per = (pol_list[-1] - min(pol_list)) / (max(pol_list) - min(pol_list)) * 100
#                 if(lower_v == 0): vol_per = 0
#                 else: vol_per = (upper_v / abs(lower_v)) * 100
#                 if(lower_p == 0): pol_per = 0
#                 else: pol_per = (upper_p / abs(lower_p)) * 100
#                 if(std_diff == 0): std_per = 0
#                 else: std_per = ((c_list[sta] - std_min) / std_diff) * 100
# #                if((max(bx_num, bn_num) + 1) >= len(t_list)): order_position = 0
#                 if(order_position == 1): order_position = 0
#                 else:
#                     xnum = c_list[sta:].index(std_max) + sta
#                     nnum = c_list[sta:].index(std_min) + sta
#                     if(max(vol_list_per, pol_list_per, std_per) < 50) and (max(vol_per, pol_per) < 100): order_position = 2
#                     if(min(vol_list_per, pol_list_per, std_per) > 50) and (min(vol_per, pol_per) > 100): order_position = 1
# #                    if(vol_per < 100) and (pol_per < 100) and (std_x_diff > std_n_diff): order_position = 4
#                     if(order_position not in (1, 2, 3, 4)): order_position = 5
# #                    if(order_position == 11) and (std_x_diff < std_n_diff): order_position = 1
# #                    if(order_position == 11) and (bx_num > bn_num): order_position = 4
# #                    std_per = round(std_max_diff / std_min_diff * 100, 2)
#                 if(std_diff >= (max_diff * 2)): order_position = 5
# #                print(sym_bol, itv, order_position, round(std_per, 1), round(vol_per, 1), round(pol_per, 1))
#                 if(order_position in (1, 2, 3, 4, 5)): break
#     if(order_position in (0, 9)): continue        
#     cal_diff = std_max_diff
#     cal_lever = c_list[sta] * 0.5 / cal_diff
#     limit_diff = cal_diff
#     if(cal_diff > max_diff): limit_diff = max_diff
#     break
#   if(order_position in (0, 9, 5)): print(sym_bol, itv, order_position)
#   else:
#         print(sym_bol, itv, round(std_per, 1), round(vol_list_per, 1), round(pol_list_per, 1), round(vol_per, 1), round(pol_per, 1))
#         upper_v, lower_v, upper_p, lower_p = 0, 0, 0, 0
#         vol_list, pol_list = [0], [0]
#         i = 0
#         for vol in range(std, -1,-1):
#             if(h_list[vol] != l_list[vol]):
#                 vol_cal = ((c_list[vol] - o_list[vol]) / (h_list[vol] - l_list[vol])) * v_list[vol]
#                 pol_cal = ((c_list[vol] - o_list[vol]) / (h_list[vol] - l_list[vol])) * p_list[vol]
#                 if(vol_cal > 0): upper_v = upper_v + vol_cal
#                 if(vol_cal < 0): lower_v = lower_v + vol_cal
#                 if(pol_cal > 0): upper_p = upper_p + pol_cal
#                 if(pol_cal < 0): lower_p = lower_p + pol_cal                
#                 vol_list.append(vol_list[i] + vol_cal)
#                 pol_list.append(vol_list[i] + pol_cal)
#                 i = i + 1
#         if(max(vol_list) == min(vol_list)): vol_list_per = 0
#         else: vol_list_per = (vol_list[-1] - vol_min) / vol_diff * 100
#         if(max(pol_list) == min(pol_list)): pol_list_per = 0
#         else: pol_list_per = (pol_list[-1] - pol_min) / pol_diff * 100
# #        std_max, std_min = max(h_list[:std+1]), min(l_list[:std+1])
# #        std_diff = std_max - std_min
#         if(std_diff == 0): std_per = 0
#         else: std_per = ((c_list[0] - std_min) / std_diff) * 100
#         if(lower_v == 0): vol_per = 0
#         else: vol_per = (upper_v / abs(lower_v)) * 100
#         if(lower_p == 0): pol_per = 0
#         else: pol_per = (upper_p / abs(lower_p)) * 100
#         print(sym_bol, itv, round(std_per, 1), round(vol_list_per, 1), round(pol_list_per, 1), round(vol_per, 1), round(pol_per, 1))

#         new_max, new_min = max(h_list[:sta]), min(l_list[:sta])
#         low_diff, upp_diff = abs(new_min - c_list[sta]), abs(new_max - c_list[sta])
#         low_per, upp_per = round(cal_lever * low_diff / c_list[sta], 2), round(cal_lever * upp_diff / c_list[sta], 2)      
#         if(max(vol_list) == min(vol_list)): vol_list_per = 0
#         else: vol_list_per = (vol_list[-1] - min(vol_list)) / (max(vol_list) - min(vol_list)) * 100
#         if(max(pol_list) == min(pol_list)): pol_list_per = 0
#         else: pol_list_per = (pol_list[-1] - min(pol_list)) / (max(pol_list) - min(pol_list)) * 100
#         std_max, std_min = max(h_list[:std+1]), min(l_list[:std+1])
#         std_diff = std_max - std_min
#         if(std_diff == 0): std_per = 0
#         else: std_per = ((c_list[0] - std_min) / std_diff) * 100
#         print(sym_bol, itv, round(std_per, 1), round(vol_list_per, 1), round(pol_list_per, 1), round(vol_per, 1), round(pol_per, 1))
#         print(c_list[sta], new_max, new_min, c_list[0], upp_per, low_per)
#         if(order_position in (1, 3)):
#             if(upp_per > low_per): cal_result = 'true'
#             else: cal_result = 'fail'
#         if(order_position in (2, 4)):
#             if(upp_per < low_per): cal_result = 'true'
#             else: cal_result = 'fail'
#         print(order_position, cal_result)
# #-------------------------------------------------------------------------------
#   order_return = [order_position, cal_result]
#   return(order_return)
# total_results = [0 ,0]
# for sym_bol in added_symbols[:30]:
#   order_return = search_calc(sym_bol)
#   if(order_return[0] in (1, 2, 3, 4)) and (order_return[1] == 'true'): total_results[0] = total_results[0] + 1
#   if(order_return[0] in (1, 2, 3, 4)) and (order_return[1] == 'fail'): total_results[1] = total_results[1] + 1
# print(total_results)
# ##############################################################################
# def search_calc(sym_bol):
#   order_position = 9
#   itv_list = [3, 5, 15, 30, 60, 120, 240, 360, 720]
#   for itv in itv_list:
# #-------------------------------------------------------------------------------
#     get_kline=session.get_kline(category="linear",symbol=sym_bol,interval=str(itv),limit=1000)['result']['list']
#     time.sleep(1)
#     kline = pd.DataFrame(get_kline)
#     t_list,o_list,h_list,l_list,c_list,v_list,p_list = [],[],[],[],[],[],[]
#     for i in range(len(kline[0])):
#       t_list.append(int(kline[0][i]))
#       o_list.append(float(kline[1][i]))
#       h_list.append(float(kline[2][i]))
#       l_list.append(float(kline[3][i]))
#       c_list.append(float(kline[4][i]))
#       v_list.append(float(kline[5][i]))
#       p_list.append(float(kline[6][i]))
# #-------------------------------------------------------------------------------
#     max_lever, min_lever, cal_lever, fr_per = 5, 10, 99, 0
#     sta = 100
#     max_diff = c_list[sta] * 0.5 / max_lever
#     min_diff = c_list[sta] * 0.5 / min_lever
#     cal_max, cal_min = max(h_list[sta:]), min(l_list[sta:])
#     xnum = h_list[sta:].index(cal_max) + sta
#     nnum = l_list[sta:].index(cal_min) + sta
#     cal_diff = cal_max - cal_min
# #    if(cal_diff < (max_diff * 2)): continue
#     cal_lever = c_list[sta] * 0.5 / cal_diff
#     limit_diff = cal_diff
#     upper_v, lower_v = 0, 0
#     upper_p, lower_p = 0, 0
#     vol_list = [0]
#     for std in range(sta,len(t_list)):
#             std_max, std_min = max(c_list[sta:std+1]), min(c_list[sta:std+1])
#             std_diff = std_max - std_min
#             std_x_diff, std_n_diff = abs(c_list[sta] - std_max), abs(c_list[sta] - std_min)
#             std_min_diff, std_max_diff = min(std_n_diff, std_x_diff), max(std_n_diff, std_x_diff)
#             if(h_list[std] != l_list[std]):
#                 vol = ((c_list[std] - o_list[std]) / (h_list[std] - l_list[std])) * v_list[std]
#                 pol = ((c_list[std] - o_list[std]) / (h_list[std] - l_list[std])) * p_list[std]
#                 if(vol > 0): upper_v = upper_v + vol
#                 if(vol < 0): lower_v = lower_v + vol
#                 if(pol > 0): upper_p = upper_p + pol
#                 if(pol < 0): lower_p = lower_p + pol
#                 vol_add = vol_list[-1] + vol
#                 vol_list.append(vol_add)
#             else:
#                 vol_add = vol_list[-1]
#                 vol_list.append(vol_add)
# #            if(std_diff > (max_diff * 2)) and (std not in (xnum, nnum)): break
# #            if(std_max_diff >= (max_diff * 1)) and (std not in (xnum, nnum)): break
#             xnum = c_list[sta:].index(std_max) + sta
#             nnum = c_list[sta:].index(std_min) + sta
#             i_vol = - min(vol_list)
#             if(max(vol_list) == min(vol_list)): add_per = 0
#             else: add_per = (vol_list[-1] - vol_list[0]) / (max(vol_list) - min(vol_list)) * 100
# #            else: add_per = (vol_list[-1] - min(vol_list)) / (max(vol_list) - min(vol_list)) * 100
#             if(lower_v == 0): vol_per = 0
#             else: vol_per = (upper_v / abs(lower_v)) * 100
#             if(lower_p == 0): pol_per = 0
#             else: pol_per = (upper_p / abs(lower_p)) * 100
#             if(std_diff == 0): std_per = 0
#             else: std_per = ((c_list[sta] - c_list[std]) / std_diff) * 100
# #            else: std_per = ((c_list[sta] - std_min) / std_diff) * 100
#             if(std_x_diff == 0): upp_lever = 99
#             else: upp_lever = c_list[sta] * 0.5 / std_x_diff
#             if(std_n_diff == 0): low_lever = 99
#             else: low_lever = c_list[sta] * 0.5 / std_n_diff
#             cal_diff = std_max_diff
#             if(cal_diff == 0): cal_lever = 99
#             else: cal_lever = c_list[sta] * 0.5 / cal_diff
#             limit_diff = cal_diff
# #            if((0 >= vol_list[-1]) and (0 <= vol_list[-2])) or ((0 <= vol_list[-1]) and (0 >= vol_list[-2])):
# #                if(0 > std_per) and (std_max_diff >= min_diff): order_position = 2
# #                if(0 < std_per) and (std_max_diff >= min_diff): order_position = 1
#             if(0 > std_per) and (add_per > std_per) and (std_max_diff >= min_diff): order_position = 2
#             if(0 < std_per) and (add_per < std_per) and (std_max_diff >= min_diff): order_position = 1
# #            if(50 > std_per) and (add_per > 50) and (std_max_diff >= min_diff): order_position = 1
# #            if(50 < std_per) and (add_per < 50) and (std_max_diff >= min_diff): order_position = 2
#             if(order_position in (1, 2)): break
#     if(order_position not in (1, 2)):
# #        print(sym_bol, itv, order_position, round(std_per, 2), round(vol_per, 2), 'continue')
#         continue
#     else:
#         new_max, new_min = max(h_list[:sta]), min(l_list[:sta])
#         low_diff, upp_diff = abs(new_min - c_list[sta]), abs(new_max - c_list[sta])
#         low_per, upp_per = round(cal_lever * low_diff / c_list[sta], 2), round(cal_lever * upp_diff / c_list[sta], 2)
#         print(sym_bol, itv, order_position, round(std_per, 2), round(add_per, 2), round(vol_per, 2), round(pol_per, 2))
#         print(c_list[sta], new_max, new_min, c_list[0], upp_per, low_per)
# #        round(upp_lever,1), round(low_lever,1))
#         break
# #-------------------------------------------------------------------------------
#   order_return = [order_position]
#   return(order_return)
# for sym_bol in added_symbols[:30]:
#   order_return = search_calc(sym_bol)
##############################################################################
################################################################################
################################################################################
################################################################################

# #binence api
# #Replit
# import calendar
# import decimal
# from datetime import datetime, timedelta
# from decimal import Decimal
# import math
# import os
# import re
# import time
# from binance.client import Client
# import numpy
# import pandas as pd
# import pytz
# import requests

# invest_usdt = 4
# retry_num = 3
# check_order_list = []

# ##############################################################################
# ##############################################################################
# kst = pytz.timezone("Asia/Seoul")
# time_str = "2026-07-02,11:30"
# dt = datetime.strptime(time_str, "%Y-%m-%d,%H:%M")
# dt = kst.localize(dt)
# origin_time = int(dt.timestamp() * 1000)

# ##############################################################################
# reset_time = int((int(time.time()) - (7 * 24 * 60 * 60)) * 1000)
# limit_time = int((int(time.time()) - (6 * 24 * 60 * 60)) * 1000)
# final_time = int((int(time.time()) - (5 * 24 * 60 * 60)) * 1000)

# if origin_time >= reset_time:
#     start_time = origin_time
# else:
#     start_time = reset_time

# ##############################################################################
# ##############################################################################
# chat_id = os.getenv("chat_id")
# order_id = os.getenv("order_id")

# # 바이낸스 클라이언트 생성 (시세 조회 등 Public API는 API Key 없이도 작동합니다)
# # API Key가 필요한 경우: Client(api_key=os.getenv("BINANCE_KEY"), api_secret=os.getenv("BINANCE_SECRET"))
# client = Client()
# try_list = []
# avail_order_num = 25
# ##############################################################################
# # 바이낸스 USDT-M 선물 24시간 티커 데이터 조회
# tickers = client.futures_ticker()
# time.sleep(1)
# df = pd.DataFrame(tickers)
# # USDT 선물 심볼만 추출
# df = df[df['symbol'].str.endswith('USDT')].copy()
# # 컬럼 타입 및 단위 보정
# # quoteVolume: 24시간 거래대금 (USDT 기준)
# # priceChangePercent: 24시간 변동률 (%) -> 바이비트 스타일 소수점으로 변환
# df['turnover24h'] = df['quoteVolume'].astype(float)
# df['lastPrice'] = df['lastPrice'].astype(float)
# df['price24hPcnt'] = df['priceChangePercent'].astype(float) / 100.0
# # 거래대금(turnover24h) 내림차순 정렬
# sort_list = df.sort_values(
#     'turnover24h', key=lambda x: x.abs(), ascending=False, ignore_index=True
# )
# # 조건 필터링: 현재가가 (invest_usdt * 2) 미만인 종목
# added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2))]
# added_symbols = added_list["symbol"].tolist()
# # -------------------------------------------------------------------------
# # 2. 바이낸스 상장 폐지 / 거래 정지 심볼 제외 로직
# # -------------------------------------------------------------------------
# final_del_list = []
# try:
#     # 방법 A: 바이낸스 선물 거래소 정보(Exchange Info)에서 TRADING 상태가 아닌 심볼 수집
#     exchange_info = client.futures_exchange_info()
#     inactive_symbols = [
#         s['symbol']
#         for s in exchange_info['symbols']
#         if s['status'] != 'TRADING'
#     ]
#     final_del_list.extend(inactive_symbols)
#     # 방법 B: 바이낸스 공식 공지사항(Announcements) API 파싱 (Delisting 키워드 검색)
#     ann_url = "https://www.binance.com/bapi/composite/v1/public/cms/article/catalog/list/query?catalogId=48&pageNo=1&pageSize=10"
#     res = requests.get(ann_url, timeout=5).json()
#     articles = res.get('data', {}).get('articles', [])
#     del_titles = [
#         a['title']
#         for a in articles
#         if 'Delist' in a['title'] or 'delist' in a['title']
#     ]
#     all_words = []
#     for title in del_titles:
#         all_words.extend(re.findall(r'\b\w+\b', title))
#     # 대문자 단어 추출 (e.g. BTC, ETH 등 심볼명)
#     uppercase_words = {word for word in all_words if word.isupper()}
#     final_del_list.extend(list(uppercase_words))
#     final_del_list = sorted(list(set(final_del_list)))
# except Exception as e:
#     print(f"상장 폐지 공지 조회 실패 (스킵): {e}")
#     final_del_list = []
# # -------------------------------------------------------------------------
# # 3. 제외 대상 정제 및 최종 try_list 확장
# # -------------------------------------------------------------------------
# # 1) 이미 보유/주문 시도 중인 try_list 제외
# added_symbols = [x for x in added_symbols if x not in try_list]
# # 2) 상장 폐지/거래 정지 대상 심볼 및 키워드 포함 심볼 제외
# added_symbols = [
#     x
#     for x in added_symbols
#     if x not in final_del_list
#     and not any(del_word in x for del_word in final_del_list)
# ]
# # 3) USDT 페어만 최종 확인
# added_symbols = [x for x in added_symbols if 'USDT' in x]
# time.sleep(1)
# print('added_symbols (필터링 후):', len(added_symbols))
# # 추가할 수량 설정 및 try_list 확장
# added_num = avail_order_num + 5
# added_symbols = added_symbols[:added_num]
# if added_symbols:
#     try_list.extend(added_symbols)
# print('added_symbols (최종 추가):', len(try_list))
# print(try_list)
# ################################################################################
# def search_calc(sym_bol):
#   order_position = 9
#   itv_list = ['3m', '5m', '15m', '30m', '1h', '2h', '4h', '6h', '12h']
#   for itv in itv_list:
# #-------------------------------------------------------------------------------
#     get_kline = client.futures_klines(symbol=sym_bol, interval=itv, limit=1000)
# # DataFrame 변환 및 컬럼 지정
#     cols = ['timestamp', 'open', 'high', 'low', 'close', 'volume', 'close_time', 'turnover', 'trades', 'tb_base', 'tb_quote', 'ignore']
#     df_kline = pd.DataFrame(get_kline, columns=cols)
# # 필요한 컬럼 타입 변환
#     numeric_cols = ['open', 'high', 'low', 'close', 'volume', 'turnover']
#     df_kline[numeric_cols] = df_kline[numeric_cols].astype(float)
#     df_kline['timestamp'] = df_kline['timestamp'].astype(int)
# # 바이비트 스타일(최신순)로 맞추려면:
#     df_kline = df_kline.iloc[::-1].reset_index(drop=True)
# # 리스트로 추출이 필요한 경우:
#     t_list = df_kline['timestamp'].tolist()
#     o_list = df_kline['open'].tolist()
#     h_list = df_kline['high'].tolist()
#     l_list = df_kline['low'].tolist()
#     c_list = df_kline['close'].tolist()
#     v_list = df_kline['volume'].tolist()
#     p_list = df_kline['turnover'].tolist()
# #-------------------------------------------------------------------------------
#     max_lever, min_lever, cal_lever, fr_per = 5, 10, 99, 0
#     sta = 0
#     max_diff = c_list[sta] * 0.5 / max_lever
#     min_diff = c_list[sta] * 0.5 / min_lever
#     cal_max, cal_min = max(h_list[sta:]), min(l_list[sta:])
#     xnum = h_list[sta:].index(cal_max) + sta
#     nnum = l_list[sta:].index(cal_min) + sta
#     cal_diff = cal_max - cal_min
#     cal_lever = c_list[sta] * 0.5 / cal_diff
#     limit_diff = cal_diff
#     for std in range(sta,len(t_list)):
#         if(h_list[std] >= c_list[sta] >= l_list[std]):
#             std_max, std_min = max(h_list[sta:std+1]), min(l_list[sta:std+1])
#             std_diff = std_max - std_min
#             std_x_diff, std_n_diff = abs(c_list[sta] - std_max), abs(c_list[sta] - std_min)
#             std_min_diff, std_max_diff = min(std_n_diff, std_x_diff), max(std_n_diff, std_x_diff)
#             xnum = h_list[sta:].index(std_max) + sta
#             nnum = l_list[sta:].index(std_min) + sta
#             if(std_min_diff > min_diff) and (std not in (xnum, nnum)):
#                 for bk in range(std,len(t_list)):
#                     bk_max, bk_min = max(h_list[std:bk+1]), min(l_list[std:bk+1])
#                     bk_x_diff, bk_n_diff = abs(c_list[std] - bk_max), abs(c_list[std] - bk_min)
#                     bx_num = h_list[std:].index(bk_max) + std
#                     bn_num = l_list[std:].index(bk_min) + std
#                     if(max(bk_x_diff, bk_n_diff) >= std_max_diff): break
#                 upper_v, lower_v = 0, 0
#                 for vol in range(sta,std+1):
#                     if(c_list[sta] > h_list[vol]): lower_v = lower_v + v_list[vol]
#                     elif(c_list[sta] < l_list[vol]): upper_v = upper_v + v_list[vol]
#                     else:
#                       if(h_list[vol] != l_list[vol]):
#                           upper_v = upper_v + (abs(c_list[sta] - h_list[vol]) / (h_list[vol] - l_list[vol]) * v_list[vol])
#                           lower_v = lower_v + (abs(c_list[sta] - l_list[vol]) / (h_list[vol] - l_list[vol]) * v_list[vol])
#                 vol_per = lower_v / (upper_v + lower_v) * 100
#                 if((max(bx_num, bn_num) + 1) >= len(t_list)): order_position = 0
#                 else:
#                     xnum = h_list[sta:].index(std_max) + sta
#                     nnum = l_list[sta:].index(std_min) + sta
#                     if(vol_per > 75) and (xnum > nnum): order_position = 11
#                     if(vol_per < 25) and (xnum < nnum): order_position = 22
#                     if(order_position == 11) and (bx_num < bn_num): order_position = 1
#                     if(order_position == 11) and (bx_num > bn_num): order_position = 4
#                     if(order_position == 22) and (bx_num < bn_num): order_position = 3
#                     if(order_position == 22) and (bx_num > bn_num): order_position = 2
#                     std_per = round(std_max_diff / (max_diff * 3) * 100, 2)
#                     if(order_position in (1, 2, 3, 4, 11, 22)) and (std_max_diff > (max_diff * 3)): order_position = 5 
#         if(order_position not in (0, 9)):
#             print(sym_bol, itv, order_position, round(vol_per, 2), std_per)
#             break
#     if(cal_diff > (max_diff * 4)): break
#     if(order_position in (0, 9)): continue
#     cal_diff = std_max_diff
#     cal_lever = c_list[sta] * 0.5 / cal_diff
#     limit_diff = cal_diff
#     if(cal_diff > max_diff): limit_diff = max_diff
#     break
#   if(order_position == 9): print(sym_bol, itv, order_position)
# #-------------------------------------------------------------------------------
#   order_return = [order_position]
#   return(order_return)
# for sym_bol in try_list:
#   order_return = search_calc(sym_bol)      
# ##############################################################################
# ##############################################################################
# ##############################################################################
# ##############################################################################
# ##############################################################################
# #bybit api
# from pybit.unified_trading import HTTP
# import pandas as pd
# import time
# from datetime import datetime, timedelta
# import calendar
# import pytz
# import decimal
# import re
# import requests
# import math
# import numpy
# from decimal import Decimal
# import os

# invest_usdt = 4
# retry_num = 3
# check_order_list = []
# ##############################################################################
# ##############################################################################
# kst = pytz.timezone("Asia/Seoul")
# time_str = "2026-07-02,11:30"
# dt = datetime.strptime(time_str, "%Y-%m-%d,%H:%M")
# dt = kst.localize(dt)
# origin_time = int(dt.timestamp() * 1000)
# ##############################################################################
# reset_time = int((int(time.time()) - (7 * 24 * 60 * 60)) * 1000)
# limit_time = int((int(time.time()) - (6 * 24 * 60 * 60)) * 1000)
# final_time = int((int(time.time()) - (5 * 24 * 60 * 60)) * 1000)
# #start_time = int(int(time.time()) * 1000)
# if(origin_time >= reset_time): start_time = origin_time
# else: start_time = reset_time
# ##############################################################################
# ##############################################################################
# chat_id = os.getenv("chat_id")
# order_id = os.getenv("order_id")
# session = HTTP(
#     testnet=False,
#     max_retries=10,
#     retry_delay=15,
#   )
# ##############################################################################
# tickers = session.get_tickers(category="linear")['result']['list']
# time.sleep(1)
# df = pd.DataFrame(tickers)
# df['turnover24h'] = df['turnover24h'].astype(float)
# df['lastPrice'] = df['lastPrice'].astype(float)
# df['price24hPcnt'] = df['price24hPcnt'].astype(float)
# trun_list = df.sort_values('turnover24h', key=lambda x: x.abs(), ascending=False, ignore_index=True)
# trun_symbols = trun_list["symbol"].tolist()
# added_trun = trun_list[(trun_list['lastPrice'] < (invest_usdt * 2))]

# added_symbols1 = added_trun["symbol"].tolist()
# added_symbols2 = added_trun["price24hPcnt"].tolist()
# added_symbols3 = added_trun["turnover24h"].tolist()
# #print(added_symbols1[:30])
# #print(added_symbols3[:30])
# #print(added_symbols2[:30])
# added_symbols = added_symbols1.copy()
# sort_list = df.sort_values('price24hPcnt', key=lambda x: x.abs(), ascending=False, ignore_index=True)
# sort_symbols = sort_list["symbol"].tolist()
# print(len(sort_symbols))
# added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2))]
# added_symbols1 = added_list["symbol"].tolist()
# added_symbols2 = added_list["price24hPcnt"].tolist()
# added_symbols3 = added_list["turnover24h"].tolist()
# #print(added_symbols1[:30])
# #print(added_symbols3[:30])
# #print(added_symbols2[:30])
# #added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2)) & (sort_list['turnover24h'] > 3e7)]
# #  added_list = sort_list[(sort_list['lastPrice'] > 0.01) & (sort_list['lastPrice'] < 2) & (sort_list['turnover24h'] > 3e+07)]
# #  added_list = sort_list[(sort_list['lastPrice'] < (invest_usdt * 2))]
# #added_symbols = added_list["symbol"].tolist()
# #print(added_symbols)
# ################################################################################
# def search_calc(sym_bol):
#   order_position = 9
#   itv_list = [3, 5, 15, 30, 60, 120, 240, 360, 720]
#   for itv in itv_list:
# #-------------------------------------------------------------------------------
#     get_kline=session.get_kline(category="linear",symbol=sym_bol,interval=str(itv),limit=1000)['result']['list']
#     time.sleep(1)
#     kline = pd.DataFrame(get_kline)
#     t_list,o_list,h_list,l_list,c_list,v_list,p_list = [],[],[],[],[],[],[]
#     for i in range(len(kline[0])):
#       t_list.append(int(kline[0][i]))
#       o_list.append(float(kline[1][i]))
#       h_list.append(float(kline[2][i]))
#       l_list.append(float(kline[3][i]))
#       c_list.append(float(kline[4][i]))
#       v_list.append(float(kline[5][i]))
#       p_list.append(float(kline[6][i]))
# #-------------------------------------------------------------------------------
#     max_lever, min_lever, cal_lever, fr_per = 5, 10, 99, 0
#     sta = 0
#     max_diff = c_list[sta] * 0.5 / max_lever
#     min_diff = c_list[sta] * 0.5 / min_lever
#     cal_max, cal_min = max(h_list[sta:]), min(l_list[sta:])
#     xnum = h_list[sta:].index(cal_max) + sta
#     nnum = l_list[sta:].index(cal_min) + sta
#     cal_diff = cal_max - cal_min
#     cal_lever = c_list[sta] * 0.5 / cal_diff
#     limit_diff = cal_diff
#     for std in range(sta,len(t_list)):
#         if(h_list[std] >= c_list[sta] >= l_list[std]):
#             std_max, std_min = max(h_list[sta:std+1]), min(l_list[sta:std+1])
#             std_diff = std_max - std_min
#             std_x_diff, std_n_diff = abs(c_list[sta] - std_max), abs(c_list[sta] - std_min)
#             std_min_diff, std_max_diff = min(std_n_diff, std_x_diff), max(std_n_diff, std_x_diff)
#             xnum = h_list[sta:].index(std_max) + sta
#             nnum = l_list[sta:].index(std_min) + sta
#             if(std_min_diff > min_diff) and (std not in (xnum, nnum)):
#                 for bk in range(std,len(t_list)):
#                     bk_max, bk_min = max(h_list[std:bk+1]), min(l_list[std:bk+1])
#                     bk_x_diff, bk_n_diff = abs(c_list[std] - bk_max), abs(c_list[std] - bk_min)
#                     bx_num = h_list[std:].index(bk_max) + std
#                     bn_num = l_list[std:].index(bk_min) + std
#                     if(max(bk_x_diff, bk_n_diff) >= std_max_diff): break
#                 upper_v, lower_v = 0, 0
#                 for vol in range(sta,std+1):
#                     if(c_list[sta] > h_list[vol]): lower_v = lower_v + v_list[vol]
#                     elif(c_list[sta] < l_list[vol]): upper_v = upper_v + v_list[vol]
#                     else:
#                       if(h_list[vol] != l_list[vol]):
#                           upper_v = upper_v + (abs(c_list[sta] - h_list[vol]) / (h_list[vol] - l_list[vol]) * v_list[vol])
#                           lower_v = lower_v + (abs(c_list[sta] - l_list[vol]) / (h_list[vol] - l_list[vol]) * v_list[vol])
#                 vol_per = lower_v / (upper_v + lower_v) * 100
#                 if((max(bx_num, bn_num) + 1) >= len(t_list)): order_position = 0
#                 else:
#                     xnum = h_list[sta:].index(std_max) + sta
#                     nnum = l_list[sta:].index(std_min) + sta
#                     if(vol_per > 75) and (xnum > nnum): order_position = 11
#                     if(vol_per < 25) and (xnum < nnum): order_position = 22
#                     if(order_position == 11) and (bx_num < bn_num): order_position = 1
#                     if(order_position == 11) and (bx_num > bn_num): order_position = 4
#                     if(order_position == 22) and (bx_num < bn_num): order_position = 3
#                     if(order_position == 22) and (bx_num > bn_num): order_position = 2
#                     std_per = round(std_max_diff / (max_diff * 3) * 100, 2)
#                     if(order_position in (1, 2, 3, 4, 11, 22)) and (std_max_diff > (max_diff * 3)): order_position = 5 
#         if(order_position not in (0, 9)):
#             print(sym_bol, itv, order_position, round(vol_per, 2), std_per)
#             break
#     if(cal_diff > (max_diff * 4)): break
#     if(order_position in (0, 9)): continue
#     cal_diff = std_max_diff
#     cal_lever = c_list[sta] * 0.5 / cal_diff
#     limit_diff = cal_diff
#     if(cal_diff > max_diff): limit_diff = max_diff
#     break
#   if(order_position == 9): print(sym_bol, itv, order_position)
# #-------------------------------------------------------------------------------
#   order_return = [order_position]
#   return(order_return)
# for sym_bol in added_symbols[:30]:
#   order_return = search_calc(sym_bol)      
##############################################################################
# def search_calc(sym_bol):
#   order_position = 9
#   itv_list = [3, 5, 15, 30, 60, 120, 240, 360, 720]
#   for itv in itv_list:
# #-------------------------------------------------------------------------------
#     get_kline=session.get_kline(category="linear",symbol=sym_bol,interval=str(itv),limit=1000)['result']['list']
#     time.sleep(1)
#     kline = pd.DataFrame(get_kline)
#     t_list,o_list,h_list,l_list,c_list,v_list,p_list = [],[],[],[],[],[],[]
#     for i in range(len(kline[0])):
#       t_list.append(int(kline[0][i]))
#       o_list.append(float(kline[1][i]))
#       h_list.append(float(kline[2][i]))
#       l_list.append(float(kline[3][i]))
#       c_list.append(float(kline[4][i]))
#       v_list.append(float(kline[5][i]))
#       p_list.append(float(kline[6][i]))
# #-------------------------------------------------------------------------------
#     max_lever, min_lever, cal_lever, fr_per = 5, 10, 99, 0
#     sta = 100
#     max_diff = c_list[sta] * 0.5 / max_lever
#     min_diff = c_list[sta] * 0.5 / min_lever
#     cal_max, cal_min = max(h_list[sta:]), min(l_list[sta:])
#     xnum = h_list[sta:].index(cal_max) + sta
#     nnum = l_list[sta:].index(cal_min) + sta
#     cal_diff = cal_max - cal_min
#     cal_lever = c_list[sta] * 0.5 / cal_diff
#     limit_diff = cal_diff
#     for std in range(sta,len(t_list)):
#         if(h_list[std] >= c_list[sta] >= l_list[std]):
#             std_max, std_min = max(h_list[sta:std+1]), min(l_list[sta:std+1])
#             std_diff = std_max - std_min
#             std_x_diff, std_n_diff = abs(c_list[sta] - std_max), abs(c_list[sta] - std_min)
#             std_min_diff, std_max_diff = min(std_n_diff, std_x_diff), max(std_n_diff, std_x_diff)
#             if(std_min_diff > min_diff):
#                 upper_v, lower_v = 0, 0
#                 for vol in range(sta,std+1):
#                     if(c_list[sta] > h_list[vol]): lower_v = lower_v + v_list[vol]
#                     elif(c_list[sta] < l_list[vol]): upper_v = upper_v + v_list[vol]
#                     else:
#                       if(h_list[vol] != l_list[vol]):
#                           upper_v = upper_v + (abs(c_list[sta] - h_list[vol]) / (h_list[vol] - l_list[vol]) * v_list[vol])
#                           lower_v = lower_v + (abs(c_list[sta] - l_list[vol]) / (h_list[vol] - l_list[vol]) * v_list[vol])
#                 vol_per = lower_v / (upper_v + lower_v) * 100
#                 if(vol_per > 75): order_position = 11
#                 if(vol_per < 25): order_position = 22
#                 xnum = h_list[sta:].index(std_max) + sta
#                 nnum = l_list[sta:].index(std_min) + sta
#                 if(order_position == 11) and (xnum > nnum): order_position = 1
#                 if(order_position == 22) and (xnum < nnum): order_position = 1
#         if(order_position in (1, 2, 11, 22)): break
# #    if(order_position not in (1, 2)) and (std_max_diff > (max_diff * 2)):
# #        print(sym_bol, itv, "pass", vol_per)
# #        break
#     if(order_position not in (1, 2, 11, 22)): continue
#     std_n_lever = round(c_list[sta] * 0.5 / std_n_diff, 2)
#     std_x_lever = round(c_list[sta] * 0.5 / std_x_diff, 2)
#     std_max_lever = round(c_list[sta] * 0.5 / std_diff, 2)
#     std_per = round((c_list[sta] - std_min) / (std_max - std_min) * 100, 2)

#     upper_v, lower_v = 0, 0
#     for new in range(std+1):
#         if(c_list[0] > h_list[new]): lower_v = lower_v + v_list[new]
#         elif(c_list[0] < l_list[new]): upper_v = upper_v + v_list[new]
#         else:
#             if(h_list[new] != l_list[new]):
#                 upper_v = upper_v + (abs(c_list[0] - h_list[new]) / (h_list[new] - l_list[new]) * v_list[new])
#                 lower_v = lower_v + (abs(c_list[0] - l_list[new]) / (h_list[new] - l_list[new]) * v_list[new])
#     new_per = lower_v / (upper_v + lower_v) * 100
#     upper_per = round(abs(c_list[sta] - max(h_list[:sta+1])) * min(std_n_lever, std_x_lever) / c_list[sta], 2)
#     lower_per = round(abs(c_list[sta] - min(l_list[:sta+1])) * min(std_n_lever, std_x_lever) / c_list[sta], 2)
#     if(cal_diff > max_diff): limit_diff = max_diff
#     print(sym_bol, itv, order_position, round(vol_per, 2), round(new_per, 2))
#     print(std_x_lever, std_n_lever, std_max_lever, std_per)
#     print(c_list[sta], max(h_list[:sta+1]), min(l_list[:sta+1]), c_list[0], upper_per, lower_per)
#     break
# #-------------------------------------------------------------------------------
#   order_return = [order_position]
#   return(order_return)
# for sym_bol in added_symbols[:30]:
#   order_return = search_calc(sym_bol)      
##############################################################################
# def search_calc(sym_bol):
#   order_position = 9
#   itv_list = [3, 5, 15, 30, 60, 120, 240, 360, 720]
#   for itv in itv_list:
# #-------------------------------------------------------------------------------
#     get_kline=session.get_kline(category="linear",symbol=sym_bol,interval=str(itv),limit=1000)['result']['list']
#     time.sleep(1)
#     kline = pd.DataFrame(get_kline)
#     t_list,o_list,h_list,l_list,c_list,v_list,p_list = [],[],[],[],[],[],[]
#     for i in range(len(kline[0])):
#       t_list.append(int(kline[0][i]))
#       o_list.append(float(kline[1][i]))
#       h_list.append(float(kline[2][i]))
#       l_list.append(float(kline[3][i]))
#       c_list.append(float(kline[4][i]))
#       v_list.append(float(kline[5][i]))
#       p_list.append(float(kline[6][i]))
# #-------------------------------------------------------------------------------
#     max_lever, min_lever, cal_lever, fr_per = 5, 10, 99, 0
#     sta = 100
#     max_diff = c_list[sta] * 0.5 / max_lever
#     min_diff = c_list[sta] * 0.5 / min_lever
#     cal_max, cal_min = max(h_list[sta:]), min(l_list[sta:])
#     xnum = h_list[sta:].index(cal_max) + sta
#     nnum = l_list[sta:].index(cal_min) + sta
#     cal_diff = cal_max - cal_min
#     cal_lever = c_list[sta] * 0.5 / cal_diff
#     limit_diff = cal_diff
#     for fr in range(sta,len(t_list)):
#         fr_max, fr_min = max(h_list[sta:fr+1]), min(l_list[sta:fr+1])
#         fr_x_diff, fr_n_diff = abs(c_list[sta] - fr_max), abs(c_list[sta] - fr_min)
#         fr_min_diff, fr_max_diff = min(fr_n_diff, fr_x_diff), max(fr_n_diff, fr_x_diff)
#         if(fr_min_diff > min_diff) and ((fr_max_diff * 0.5) > fr_min_diff):
#             order_position = 0
#             break
#     xnum = h_list[sta:].index(fr_max) + sta
#     nnum = l_list[sta:].index(fr_min) + sta
#     if(order_position == 0):
#       for bk in range(fr,len(t_list)):
#         bk_max, bk_min = max(h_list[fr:bk+1]), min(l_list[fr:bk+1])
#         if(nnum > xnum) and (bk_max >= c_list[0]): order_position = 3
#         if(nnum < xnum) and (bk_min <= c_list[0]): order_position = 3
#         if(order_position == 3): break
#     if(nnum == xnum): break
#     if(order_position == 3):
#         std_max, std_min = max(h_list[sta:bk+1]), min(l_list[sta:bk+1])
#         xnum = h_list[sta:].index(std_max) + sta
#         nnum = l_list[sta:].index(std_min) + sta
#         upper_v, lower_v = 0, 0
#         for std in range(sta,bk+1):
#             if(c_list[sta] > h_list[std]): lower_v = lower_v + v_list[std]
#             elif(c_list[sta] < l_list[std]): upper_v = upper_v + v_list[std]
#             else:
#               if(h_list[std] != l_list[std]):
#                   upper_v = upper_v + (abs(c_list[sta] - h_list[std]) / (h_list[std] - l_list[std]) * v_list[std])
#                   lower_v = lower_v + (abs(c_list[sta] - l_list[std]) / (h_list[std] - l_list[std]) * v_list[std])
#         vol_per = lower_v / (upper_v + lower_v) * 100

#         upper_v, lower_v = 0, 0
#         for std in range(bk+1):
#             if(c_list[0] > h_list[std]): lower_v = lower_v + v_list[std]
#             elif(c_list[0] < l_list[std]): upper_v = upper_v + v_list[std]
#             else:
#               if(h_list[std] != l_list[std]):
#                   upper_v = upper_v + (abs(c_list[0] - h_list[std]) / (h_list[std] - l_list[std]) * v_list[std])
#                   lower_v = lower_v + (abs(c_list[0] - l_list[std]) / (h_list[std] - l_list[std]) * v_list[std])
#         new_per = lower_v / (upper_v + lower_v) * 100

#         std_x_diff, std_n_diff = abs(c_list[sta] - std_max), abs(c_list[sta] - std_min)
#         if(std_x_diff > std_n_diff) and ((std_x_diff * 0.5) > std_n_diff): order_position = 2
#         if(std_x_diff < std_n_diff) and ((std_n_diff * 0.5) > std_x_diff): order_position = 1
#         cal_diff = min(std_n_diff, std_x_diff)
#         cal_lever = c_list[sta] * 0.5 / cal_diff
#         limit_diff = cal_diff
#         if(cal_diff > max_diff): limit_diff = max_diff
#         cal_max, cal_min = std_max, std_min
#         cal_per = round((c_list[sta] - cal_min) / (cal_max - cal_min) * 100, 2)
#     if(order_position in (0, 9)): continue
#     limit_diff = cal_diff
#     if(cal_diff > max_diff): limit_diff = max_diff
# #    limit_diff = max_diff
#     print(sym_bol, itv, order_position, round(vol_per, 2), round(new_per, 2))
#     print(c_list[sta], max(h_list[:sta+1]), min(l_list[:sta+1]), c_list[0])
#     break
# #-------------------------------------------------------------------------------
#   order_return = [order_position]
#   return(order_return)
# for sym_bol in added_symbols[:30]:
#   order_return = search_calc(sym_bol)      
##############################################################################
# def search_calc(sym_bol, accum_num):
#   order_position = 9
#   itv_list = [3, 5, 15, 30, 60, 120, 240, 360, 720]
#   for itv in itv_list:
# #-------------------------------------------------------------------------------
#     get_kline=session.get_kline(category="linear",symbol=sym_bol,interval=str(itv),limit=1000)['result']['list']
#     time.sleep(1)
#     kline = pd.DataFrame(get_kline)
#     t_list,o_list,h_list,l_list,c_list,v_list,p_list = [],[],[],[],[],[],[]
#     for i in range(len(kline[0])):
#       t_list.append(int(kline[0][i]))
#       o_list.append(float(kline[1][i]))
#       h_list.append(float(kline[2][i]))
#       l_list.append(float(kline[3][i]))
#       c_list.append(float(kline[4][i]))
#       v_list.append(float(kline[5][i]))
#       p_list.append(float(kline[6][i]))
# #-------------------------------------------------------------------------------
#     max_lever, min_lever, cal_lever, fr_per = 5, 10, 99, 0
#     sta = 0
#     max_diff = c_list[sta] * 0.5 / max_lever
#     min_diff = c_list[sta] * 0.5 / min_lever
#     cal_max, cal_min = max(h_list[sta:]), min(l_list[sta:])
#     xnum = h_list[sta:].index(cal_max) + sta
#     nnum = l_list[sta:].index(cal_min) + sta
#     cal_diff = cal_max - cal_min
#     cal_lever = c_list[sta] * 0.5 / cal_diff
#     for std in range(sta,len(t_list)):
#       if(nnum > xnum):
#         std_max, std_min = max(h_list[sta:xnum+1]), min(l_list[sta:xnum+1])
#         xnum = h_list[sta:].index(std_max) + sta
#         nnum = l_list[sta:].index(std_min) + sta
#         if(nnum == xnum): break
#         std_diff = std_max - std_min
#         std_lever = c_list[sta] * 0.5 / std_diff
#         print(sym_bol, itv, round(std_lever, 2))
#         if(std_diff < min_diff): break
#         for bk in range(xnum, len(t_list)):
#             if(l_list[bk] <= std_min): break
#         if(h_list[bk] == l_list[bk]): st_vol = v_list[bk]
#         else: st_vol = v_list[bk] * abs((h_list[bk] - std_min) / (h_list[bk] - l_list[bk]))
#         bk_vol = sum(v_list[xnum:bk]) + st_vol
#         fr_vol = sum(v_list[sta:xnum])
#         fr_per = fr_vol / bk_vol * 100
#         order_position = 22
#         if(fr_per < 100): order_position = 2
#         cal_max, cal_min, cal_diff, cal_lever = std_max, std_min, std_diff, std_lever
#         print(sym_bol, itv, round(cal_lever, 2), round(fr_per, 2))
#         print(order_position, xnum, nnum, bk, h_list[xnum], l_list[nnum], h_list[std])
#         continue
#       if(nnum < xnum):
#         std_max, std_min = max(h_list[sta:nnum+1]), min(l_list[sta:nnum+1])
#         xnum = h_list[sta:].index(std_max) + sta
#         nnum = l_list[sta:].index(std_min) + sta
#         if(nnum == xnum): break
#         std_diff = std_max - std_min
#         std_lever = c_list[sta] * 0.5 / std_diff
#         print(sym_bol, itv, round(std_lever, 2))
#         if(std_diff < min_diff): break
#         for bk in range(nnum, len(t_list)):
#             if(h_list[bk] >= std_max): break
#         if(h_list[bk] == l_list[bk]): st_vol = v_list[bk]
#         else: st_vol = v_list[bk] * abs((std_max - l_list[bk]) / (h_list[bk] - l_list[bk]))
#         bk_vol = sum(v_list[nnum:bk]) + st_vol
#         fr_vol = sum(v_list[sta:nnum])
#         fr_per = fr_vol / bk_vol * 100
#         order_position = 11
#         if(fr_per < 100): order_position = 1
#         cal_max, cal_min, cal_diff, cal_lever = std_max, std_min, std_diff, std_lever
#         print(sym_bol, itv, round(cal_lever, 2), round(fr_per, 2))
#         print(order_position, xnum, nnum, bk, h_list[xnum], l_list[nnum], h_list[std])
#         continue
#       if(nnum == xnum): break
#     if(order_position == 9): continue
#     limit_idff = cal_diff
#     if(cal_diff > max_diff): limit_idff = max_diff
#     break
#-------------------------------------------------------------------------------
#   order_return = [order_position]
#   return(order_return)
# for sym_bol in added_symbols[:30]:
#   order_return = search_calc(sym_bol)
# ##############################################################################
# def search_calc(sym_bol):
#   order_position = 9
#   itv_list = [3, 5, 15, 30, 60, 120, 240, 360, 720]
#   for itv in itv_list:
# #-------------------------------------------------------------------------------
#     get_kline=session.get_kline(category="linear",symbol=sym_bol,interval=str(itv),limit=1000)['result']['list']
#     time.sleep(1)
#     kline = pd.DataFrame(get_kline)
#     t_list,o_list,h_list,l_list,c_list,v_list,p_list = [],[],[],[],[],[],[]
#     for i in range(len(kline[0])):
#       t_list.append(int(kline[0][i]))
#       o_list.append(float(kline[1][i]))
#       h_list.append(float(kline[2][i]))
#       l_list.append(float(kline[3][i]))
#       c_list.append(float(kline[4][i]))
#       v_list.append(float(kline[5][i]))
#       p_list.append(float(kline[6][i]))
# #-------------------------------------------------------------------------------
#     max_lever, min_lever, cal_lever, fr_per = 5, 10, 99, 0
#     sta = 0
#     max_diff = c_list[sta] * 0.5 / max_lever
#     min_diff = c_list[sta] * 0.5 / min_lever
#     std_max, std_min = max(c_list[sta:]), min(c_list[sta:])
#     xnum = c_list[sta:].index(std_max) + sta
#     nnum = c_list[sta:].index(std_min) + sta
#     max_vol = sum(v_list[min(xnum, nnum):max(xnum, nnum)+1])
#     le_diff = std_max - std_min
#     limit_diff = le_diff
#     std_diff = le_diff / max_vol
#     std_vol = max_vol / le_diff
#     h_num, l_num = 0, 0
#     for std in range(sta,len(t_list)):
#         cal_max, cal_min = max(h_list[sta:std+1]), min(l_list[sta:std+1])
#         h_diff = cal_max - c_list[sta]
#         l_diff = c_list[sta] - cal_min
#         if(h_num == 0) and (max_diff >= h_diff >= min_diff) and (l_list[0] <= min(l_list[:std+1])): h_num = std
#         if(l_num == 0) and (max_diff >= l_diff >= min_diff) and (h_list[0] >= max(h_list[:std+1])): l_num = std
#         if(h_num != 0) or (l_num != 0): break
#     if(h_num == 0) and (l_num == 0):
#       if(max(h_diff, l_diff) > max_diff):
#         print(sym_bol, itv)
#         break
#       else: continue

#     if(h_num != 0):
#       for h_std in range(h_num, len(t_list)):
#         if(l_list[h_std] <= c_list[sta]):
#           order_position = 11
#           break
#     if(order_position == 11):
#           fr_max = max(h_list[sta:h_std+1])
#           fr_num = h_list[sta:].index(fr_max) + sta
#           fr_vol = sum(v_list[sta:fr_num])
#           ba_vol = sum(v_list[fr_num:h_std+1])
#           fr_per = fr_vol / ba_vol * 100
#           cal_diff = fr_max - c_list[sta]
#           cal_lever = c_list[sta] * 0.5 / cal_diff
#           limit_diff = cal_diff
#           if(fr_per > 100) and (max_lever <= cal_lever <= min_lever): order_position = 1
#           if(fr_per < 100) and (max_lever <= cal_lever <= min_lever): order_position = 3
#           print(sym_bol, itv, round(cal_lever, 2), round(fr_per, 2))

#     if(l_num != 0):
#       for l_std in range(l_num, len(t_list)):
#         if(h_list[l_std] >= c_list[sta]):
#           order_position = 22
#           break
#     if(order_position == 22):
#           fr_max = min(l_list[sta:l_std+1])
#           fr_num = l_list[sta:].index(fr_max) + sta
#           fr_vol = sum(v_list[sta:fr_num])
#           ba_vol = sum(v_list[fr_num:l_std+1])
#           fr_per = fr_vol / ba_vol * 100
#           cal_diff = abs(fr_max - c_list[sta])
#           cal_lever = c_list[sta] * 0.5 / cal_diff
#           limit_diff = cal_diff
#           if(fr_per < 100) and (max_lever <= cal_lever <= min_lever): order_position = 3
#           if(fr_per > 100) and (max_lever <= cal_lever <= min_lever): order_position = 2
#           print(sym_bol, itv, round(cal_lever, 2), round(fr_per, 2))
#     if(min(h_diff, l_diff) > max_diff): break
#     if(order_position == 9): continue
#     break
# #-------------------------------------------------------------------------------
#   order_return = [order_position]
#   return(order_return)
# for sym_bol in added_symbols[:30]:
#   order_return = search_calc(sym_bol)
# ##############################################################################
# def search_calc(sym_bol):
#       order_position = 9
#       itv_list = [3, 5, 15, 30, 60, 120, 240, 360, 720]
#       for itv in itv_list:
#     #-------------------------------------------------------------------------------
#         get_kline=session.get_kline(category="linear",symbol=sym_bol,interval=str(itv),limit=1000)['result']['list']
#         time.sleep(1)
#         kline = pd.DataFrame(get_kline)
#         t_list,o_list,h_list,l_list,c_list,v_list,p_list = [],[],[],[],[],[],[]
#         for i in range(len(kline[0])):
#           t_list.append(int(kline[0][i]))
#           o_list.append(float(kline[1][i]))
#           h_list.append(float(kline[2][i]))
#           l_list.append(float(kline[3][i]))
#           c_list.append(float(kline[4][i]))
#           v_list.append(float(kline[5][i]))
#           p_list.append(float(kline[6][i]))
#     #-------------------------------------------------------------------------------
#         max_lever, min_lever, cal_lever, fr_per = 5, 10, 99, 0
#         sta = 50
#         max_diff = c_list[sta] * 0.5 / max_lever
#         min_diff = c_list[sta] * 0.5 / min_lever
#         std_max, std_min = max(c_list[sta:]), min(c_list[sta:])
#         xnum = c_list[sta:].index(std_max) + sta
#         nnum = c_list[sta:].index(std_min) + sta
#         max_vol = sum(v_list[min(xnum, nnum):max(xnum, nnum)+1])
#         le_diff = std_max - std_min
#         std_diff = le_diff / max_vol
#         std_vol = max_vol / le_diff
#         h_num, l_num = 0, 0
#         for std in range(sta,len(t_list)):
#             cal_max, cal_min = max(h_list[sta:std+1]), min(l_list[sta:std+1])
#             h_diff = cal_max - c_list[sta]
#             l_diff = c_list[sta] - cal_min
#             if(h_num == 0) and (max_diff >= h_diff >= min_diff): h_num = std
#             if(l_num == 0) and (max_diff >= l_diff >= min_diff): l_num = std
#             if(h_num != 0) and (l_num != 0): break
#             if(std == len(t_list)-1) and ((h_num != 0) or (l_num != 0)): break
#         if(h_num == 0) and (l_num == 0): continue
#         if(h_num != 0) and (l_num != 0):
#           if(h_num < l_num):
#             k_vol = sum(v_list[sta:h_num+1])
#             kk_diff = k_vol / h_diff
#             k_order = 44
#           else:
#             k_vol = sum(v_list[sta:l_num+1])
#             kk_diff = k_vol / l_diff
#             k_order = 33
#         if(h_num == 0):
#           k_vol = sum(v_list[sta:l_num+1])
#           kk_diff = k_vol / l_diff
#           k_order = 33
#         if(l_num == 0):
#           k_vol = sum(v_list[sta:h_num+1])
#           kk_diff = k_vol / h_diff
#           k_order = 44
#         k_per = round(kk_diff / std_vol * 100, 2)
#         print(sym_bol, itv, k_order,k_per,c_list[sta], c_list[0])

#         if(h_num != 0):
#           for h_std in range(h_num, len(t_list)):
#             if(l_list[h_std] <= c_list[sta]):
#               order_position = 11
#               break
#         if(order_position == 11):
#           fr_max = max(h_list[sta:h_std+1])
#           fr_num = h_list[sta:].index(fr_max) + sta
#           fr_vol = sum(v_list[sta:fr_num])
#           ba_vol = sum(v_list[fr_num:h_std+1])
#           fr_per = round(fr_vol / ba_vol * 100, 2)
#           cal_diff = fr_max - c_list[sta]
#           cal_lever = round(c_list[sta] * 0.5 / cal_diff, 2)
#           print(order_position,h_num,c_list[sta], c_list[0],fr_per,cal_lever)

#         if(l_num != 0):
#           for l_std in range(l_num, len(t_list)):
#             if(h_list[l_std] >= c_list[sta]):
#               order_position = 22
#               break
#         if(order_position == 22):
#           fr_max = min(l_list[sta:l_std+1])
#           fr_num = l_list[sta:].index(fr_max) + sta
#           fr_vol = sum(v_list[sta:fr_num])
#           ba_vol = sum(v_list[fr_num:l_std+1])
#           fr_per = round(fr_vol / ba_vol * 100, 2)
#           cal_diff = abs(fr_max - c_list[sta])
#           cal_lever = round(c_list[sta] * 0.5 / cal_diff, 2)
#           print(order_position,l_num,c_list[sta], c_list[0],fr_per,cal_lever)
#         if(order_position == 9): continue
# #          if(min(abs(std_max - c_list[0]), abs(std_min - c_list[0]))>=max_diff): continue

#         break
#     #-------------------------------------------------------------------------------
#       #print(sym_bol, itv, order_position)
#       order_return = [order_position]
#       return(order_return)
# for sym_bol in added_symbols[:30]:
#   order_return = search_calc(sym_bol)

