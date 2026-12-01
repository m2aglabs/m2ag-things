#  Copyright (c) 2021. https://m2aglabs.com
#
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
import json
from statistics import median
import sys


VERSION="0.2.0"

class Bme680(threading.Thread):

    def __init__(self, _config, _logging, _callback):
        threading.Thread.__init__(self)
        self.offsets = {}
        if 'offsets' in _config['init']:
            self.offsets = _config['init']['offsets']
        if 'name' in _config['init']:
            self.name = _config['init']['name']
        else:
            self.name = _config['init']['device'].lower()
        # self.data = _config['init']['data']
        self.enable = True
        self.callback = _callback
        self.logging = _logging

    def stop(self):
        self.enable = False
        sys.exit(0)

    def run(self):
        proc = subprocess.Popen(['./device/helpers/bsec_bme680'], stdout=subprocess.PIPE)
        list_iaq_accuracy = []
        list_pressure = []
        list_gas = []
        list_temperature = []
        list_iaq = []
        list_humidity = []
        lists_iaq = []
        list_co2 = []
        listb_voc = []
        list_status = []
        sequence = 0

        for line in iter(proc.stdout.readline, ''):
            try:
                line_json = json.loads(line.decode("utf-8"))  # process line-by-line
            except json.JSONDecodeError:
                if not self.enable:
                    sys.exit(0)
                continue

            line_dict = dict(line_json)

            list_iaq_accuracy.append(int(line_dict['iaq_accuracy']))
            list_pressure.append(float(line_dict['pressure']))
            list_gas.append(int(line_dict['gas']))
            list_temperature.append(float(line_dict['temperature']))
            list_iaq.append(float(line_dict['iaq']))
            list_humidity.append(float(line_dict['humidity']))
            lists_iaq.append(float(line_dict['static_iaq']))
            list_co2.append(float(line_dict['co2_equivalent']))
            listb_voc.append(float(line_dict['breath_voc_equivalent']))
            list_status.append(int(line_dict['status']))

            if len(list_iaq_accuracy) == 20:
                # generate the median for each value
                iaq_accuracy = median(list_iaq_accuracy)
                pressure = median(list_pressure)
                gas = median(list_gas)
                temperature = median(list_temperature)
                iaq = median(list_iaq)
                humidity = median(list_humidity)
                s_iaq = median(lists_iaq)
                e_co2 = median(list_co2)
                b_voc = median(listb_voc)
                status = median(list_status)

                # clear lists
                list_iaq_accuracy.clear()
                list_pressure.clear()
                list_gas.clear()
                list_temperature.clear()
                list_iaq.clear()
                list_humidity.clear()
                lists_iaq.clear()
                list_co2.clear()
                listb_voc.clear()
                list_status.clear()

                # Temperature Offset
                # temperature = temperature + 2

                payload = {"iaq_accuracy": round(iaq_accuracy), "iaq": round(iaq), "temperature": round(temperature, 1),
                           "humidity": round(humidity, 1), "pressure": round(pressure, 1), "gas": gas,
                           "static_iaq": round(s_iaq, 1), "eco2": round(e_co2), "bvoc": round(b_voc, 7),
                           "status": round(status), "seq": sequence}
                self.logging.debug(payload)
                sequence += 1
                if sequence > 1000:
                    sequence = 0
                self.callback("bme680", { "bme680":  payload })


if __name__ == '__main__':
    pass
#  run()
