from datetime import datetime
import pytz
import psutil
import os
import signal
import json
import sys
import subprocess

sys.tracebacklimit = 0


def process_exists(process_name):
    si = subprocess.STARTUPINFO()
    si.dwFlags |= subprocess.STARTF_USESHOWWINDOW

    call = 'TASKLIST', '/FI', 'imagename eq %s' % process_name
    # use buildin check_output right away
    output = subprocess.check_output(call, startupinfo=si).decode()
    # check in last line for process name
    last_line = output.strip().split('\r\n')[-1]
    # because Fail message could be translated
    return last_line.lower().startswith(process_name.lower())


def windowPreventMultipleJob():
    if (os.path.exists(r"config\pathConfig.json")):
        with open("config/pathConfig.json", "r") as f:
            my_dict_path = json.load(f)

        if (("path_config_job" in my_dict_path) == True):
            if (os.path.exists(my_dict_path["path_config_job"])):
                with open(my_dict_path["path_config_job"], "r") as g:
                    formNameDict = json.load(g)
                    if (("fileExe" in formNameDict) == True):
                        fileName = formNameDict["fileExe"]
                        fileApp = formNameDict["path_app"]
                        try:
                            if process_exists(fileName) == True:
                                si = subprocess.STARTUPINFO()
                                si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                                # si.wShowWindow = subprocess.SW_HIDE # default
                                # subprocess.call(
                                #     'start /wait "Window Prevent Multiple Job" "'+fileApp+'"', startupinfo=si)
                                # os.system(
                                #     'start /wait "Window Prevent Multiple Job" "'+fileApp+'"')

                                process = subprocess.Popen([fileApp])
                                process.wait()
                                process.terminate()
                            windowPreventMultipleJob()
                        except:
                            print("Error Silahkan Ulang Kembali")
                            sys.exit(1)
                    else:
                        print("File Json Tidak Ditemukan")
                        sys.exit(1)
            else:
                print("Data formName Tidak Ditemukan")
                sys.exit(1)
        else:
            print("Config Error")
            sys.exit(1)
    else:
        print("Config Error")
        sys.exit(1)


windowPreventMultipleJob()
