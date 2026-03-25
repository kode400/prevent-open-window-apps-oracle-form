import subprocess
from datetime import datetime
import pytz
import psutil
import os
import signal
import json
import sys

sys.tracebacklimit = 0


def get_pid_of_app(app_image_name):
    final_list = []
    app_image_name = app_image_name.lower()
    startupinfo = subprocess.STARTUPINFO()
    startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    command = subprocess.Popen(
        ['tasklist', '/FI', f'IMAGENAME eq {app_image_name}', '/fo', 'CSV'], startupinfo=startupinfo, stdout=subprocess.PIPE, shell=False)
    msg = command.communicate()
    output = str(msg[0])
    if 'INFO' not in output:
        output_list = output.lower().split(app_image_name)
        for i in range(1, len(output_list)):
            j = int(output_list[i].replace("\"", '')[1:].split(',')[0])
            if j not in final_list:
                final_list.append(j)

    return final_list


def windowPreventMultipleTotalWindowSpesific(totalWindow, fileName, dataDictTemp):
    dataPid = get_pid_of_app(fileName)

    if len(dataPid) > totalWindow:
        for data in dataPid:
            proc = psutil.Process(data)
            if len(proc.cmdline()) > 0:
                listToStr = ' '.join(
                    [str(elem) for elem in proc.cmdline()])
                if '.fmx'.lower() in listToStr.replace(" ", "").lower():
                    procDate = proc.create_time()
                    listToStrTrim = listToStr.replace(" ", "").lower()
                    if listToStrTrim not in dataDictTemp:
                        dataDictTemp[listToStrTrim] = []
                    dataDictTemp[listToStrTrim].append({
                        "pid":  proc.pid,
                        "createdTime": procDate
                    })

        try:
            if len(dataDictTemp) > 0:
                for dataSub in dataDictTemp.values():
                    if len(dataSub) > totalWindow:
                        jumlah = 1
                        dataSub.sort(
                            key=lambda x: datetime.fromtimestamp(
                                x.get('createdTime'), pytz.timezone('Asia/Jakarta')), reverse=False)
                        for v in dataSub:

                            if jumlah > totalWindow:
                                pid = v['pid']
                                try:
                                    # os.kill(
                                    #     pid, signal.SIGTERM)
                                    if psutil.pid_exists(pid):
                                        parent = psutil.Process(pid)
                                        # or parent.children() for recursive=False
                                        for child in parent.children(recursive=True):
                                            child.kill()
                                        parent.kill()
                                    else:
                                        print(None)
                                        dataDictTemp2 = {}
                                        windowPreventMultipleTotalWindowSpesific(
                                            totalWindow, fileName, dataDictTemp2)
                                except OSError:
                                    print(None)
                                    dataDictTemp2 = {}
                                    windowPreventMultipleTotalWindowSpesific(
                                        totalWindow, fileName, dataDictTemp2)
                                except:
                                    print("Error Silahkan Ulang Kembali")
                                    sys.exit(1)
                            jumlah += 1

        except psutil.NoSuchProcess:
            print(None)
            pass
        except:
            print("Error")


def windowPrevent():
    if (os.path.exists(r"config\pathConfig.json")):
        with open("config/pathConfig.json", "r") as f:
            my_dict_path = json.load(f)

        if (("path_config" in my_dict_path) == True):
            if (os.path.exists(my_dict_path["path_config"])):
                with open(my_dict_path["path_config"], "r") as g:
                    formNameDict = json.load(g)
                    if (("totalWindow" in formNameDict) == True) and (("fileExe" in formNameDict) == True):
                        totalWindow = int(formNameDict["totalWindow"])
                        fileName = formNameDict["fileExe"]
                        if totalWindow > 0:
                            dataDictTemp = {}
                            windowPreventMultipleTotalWindowSpesific(
                                totalWindow, fileName, dataDictTemp)
                        else:
                            print("Data formName kosong")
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

        if (("path_config" in my_dict_path) == True):
            if (os.path.exists(my_dict_path["path_config"])):
                with open(my_dict_path["path_config"], "r") as g:
                    formNameDict = json.load(g)
                    if (("fileExe" in formNameDict) == True):
                        fileName = formNameDict["fileExe"]
                        if process_exists(fileName) == True:
                            windowPrevent()

                        windowPreventMultipleJob()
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
