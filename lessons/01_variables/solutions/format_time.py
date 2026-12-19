def format_time(seconds):
    minutes = seconds // 60
    rest = seconds % 60
    return str(minutes) + "分" + str(rest) + "秒"
