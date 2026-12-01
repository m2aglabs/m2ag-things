#  Copyright (c) 2021. https://m2aglabs.com
#
#  Licensed under the Apache License, Version 2.0 (the "License");
#  you may not use this file except in compliance with the License.
#  You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
#  Unless required by applicable law or agreed to in writing, software
#  distributed under the License is distributed on an "AS IS" BASIS,
#  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#  See the License for the specific language governing permissions and
#  limitations under the License.
#

import subprocess
import threading
import time

import psutil
import sys

VERSION="0.2.0"

class Raspi(threading.Thread):

    def __init__(self, _config, _logging, _callback):
        threading.Thread.__init__(self)
        self.offsets = {}
        if 'offsets' in _config['init']:
            self.offsets = _config['init']['offsets']
        self.name = 'raspi'
        if 'name' in _config['init']:
            self.name = _config['init']['name']
        self.frequency = 3
        if 'frequency' in _config['init']:
            self.frequency = _config['init']['frequency']
        # self.data = _config['init']['data']
        self._static_data = {}
        for i in ['serial', 'system_type', 'hardware', 'revision', 'os_info', 'arm_ver']:
            self._static_data[i] = self.get(i)

        self.enable = True
        self.callback = _callback
        self.logging = _logging

    def stop(self):
        self.enable = False
        sys.exit(0)

    def run(self):
        while self.enable:
            payload = self._static_data
            payload['cpu_temp'] = self.get_cpu_temp()
            payload['cpu_freq'] = self.get_cpu_freq()
            self.callback(self.name, {self.name: payload})
            time.sleep(self.frequency)

    def get(self, value):
        if value == 'cpu_temp':
            return self.get_cpu_temp()
        if value == 'cpu_freq':
            return self.get_cpu_freq()
        if value == 'serial':
            return self.get_serial_number()
        if value == 'system_type':
            return self.get_system_type()
        if value == 'hardware':
            return self.get_hardware()
        if value == 'revision':
            return self.get_revision()
        if value == 'os_info':
            return self.get_os_info()
        if value == 'arm_ver':
            return self.get_arm_ver()

    @staticmethod
    def get_cpu_temp():
        val = psutil.sensors_temperatures()
        try:
            return val['cpu_thermal'][0].current
        except KeyError:
            return val['cpu-thermal'][0].current

    @staticmethod
    def get_cpu_freq():
        val = psutil.cpu_freq()
        return val.current

    @staticmethod
    def get_system_type():
        p = subprocess.Popen(
            ['/bin/cat', '/sys/firmware/devicetree/base/model'], stdout=subprocess.PIPE, )
        line = str(p.stdout.readline().decode('utf-8').rstrip())
        return line

    @staticmethod
    def get_serial_number():
        p1 = subprocess.Popen(
            ['/bin/cat', '/proc/cpuinfo'], stdout=subprocess.PIPE, )
        p2 = subprocess.Popen(['grep', 'Serial'],
                              stdin=p1.stdout, stdout=subprocess.PIPE, )
        p3 = subprocess.Popen(['cut', '-d', ' ', '-f', '2'],
                              stdin=p2.stdout, stdout=subprocess.PIPE, )
        p1.stdout.close()
        p2.stdout.close()
        line = p3.stdout.readline().decode('utf-8').rstrip()
        return hex(int(line, 16))

    @staticmethod
    def get_hardware():
        p1 = subprocess.Popen(
            ['/bin/cat', '/proc/cpuinfo'], stdout=subprocess.PIPE, )
        p2 = subprocess.Popen(['grep', 'Hardware'],
                              stdin=p1.stdout, stdout=subprocess.PIPE, )
        p3 = subprocess.Popen(['cut', '-d', ' ', '-f', '2'],
                              stdin=p2.stdout, stdout=subprocess.PIPE, )
        p1.stdout.close()
        p2.stdout.close()
        line = p3.stdout.readline().decode('utf-8').rstrip()
        return line

    @staticmethod
    def get_revision():
        p1 = subprocess.Popen(
            ['/bin/cat', '/proc/cpuinfo'], stdout=subprocess.PIPE, )
        p2 = subprocess.Popen(['grep', 'Revision'],
                              stdin=p1.stdout, stdout=subprocess.PIPE, )
        p3 = subprocess.Popen(['cut', '-d', ' ', '-f', '2'],
                              stdin=p2.stdout, stdout=subprocess.PIPE, )
        p1.stdout.close()
        p2.stdout.close()
        line = p3.stdout.readline().decode('utf-8').rstrip()
        return line

    @staticmethod
    def get_os_info():
        p1 = subprocess.Popen(
            ['/bin/cat', '/etc/os-release'], stdout=subprocess.PIPE, )
        p2 = subprocess.Popen(['grep', 'PRETTY_NAME'],
                              stdin=p1.stdout, stdout=subprocess.PIPE, )
        p3 = subprocess.Popen(['cut', '-d', '=', '-f', '2'],
                              stdin=p2.stdout, stdout=subprocess.PIPE, )
        p1.stdout.close()
        p2.stdout.close()
        line = p3.stdout.readline().decode('utf-8').rstrip()
        return line

    @staticmethod
    def get_arm_ver():
        p1 = subprocess.Popen(['/bin/uname', '-a'], stdout=subprocess.PIPE, )
        line = p1.stdout.readline().decode('utf-8').rstrip()
        return line.split(' ')[11]
