# Libraries needed (pandas is not standard and must be installed in Python)
from pathlib import Path
from textwrap import indent
import os
import requests
import sys
import json

class Frosty:
    CLIENT_ID:str = 'foo'
    BASE_URL:str = 'https://frost.met.no/'

    def __init__(self):
        self.__verbose = True

    def elements(self):
        """
        :return:
        """
        endpoint = '{}/elements/v0.jsonld'.format(Frosty.BASE_URL)
        parameters = {
        }
        rslt = self.__execute(endpoint,parameters)
        return rslt

    def getStationsInPolygon(self,coords:list):
        endpoint = '{}/sources/v0.jsonld'.format(Frosty.BASE_URL)
        parameters = {
            'types' : 'SensorSystem',
            'geometry' : 'POLYGON(({}))'.format(self.__createPolygonString(coords))
        }

        data = self.__execute(endpoint,parameters)
        rtn=[]
        for rec in data:
            rtn.append(rec['id'])

        return rtn
    def __getPolygonString(self,coords:list):
        polygonString=""
        first = True
        for rct in coords:
            polygonString = (polygonString +
                             ('' if first else ", ") +
                             "{} {}".format(rct[0], rct[1]))
            first = False

        return polygonString

    def __createPolygonString(self, coords:list):
        polygonString=""
        first = True
        for rct in coords:
            polygonString = (polygonString +
                             ('' if first else ", ") +
                             "{} {}".format(rct[0], rct[1]))
            first = False

        return polygonString

    def __execute(self,url:str,args:dict):
        print(" >> IN::\n{}\n{}\n << IN:\n".format(Frosty.CLIENT_ID, json.dumps(args, indent=4)))
        rsp = requests.get(url, args, auth=(Frosty.CLIENT_ID, '')).json()

        print(' >> OUT::\n{}\n << OUT::'.format(json.dumps(rsp, indent=4)))

        if 'error' in rsp:
            raise RuntimeError("Failed to pull stations for coords\nReason:{}\n{}"
                               .format(rsp['error']['message'],
                                       rsp['error']['reason']))

        return rsp['data']

##
##
##

test_coordinates = [
    [5.992728166721567, 58.252305301455586 ],
    [4.696167455465764, 58.90521313717829  ],
    [4.696167455465764, 59.623880811930604 ],
    [6.893727983017941, 59.90050926772168  ],
    [8.607825194508637, 58.95057492246511  ],
    [8.497947168131038, 57.97374010497002  ]
]

h = os.path.join(Path.home(),'frosty_client.txt')
if not os.path.exists(h):
    print(f" !! {h} does not exist",file=sys.stderr)
    sys.exit(1)

with open(h,"r") as clientIdFile:
    Frosty.CLIENT_ID = clientIdFile.readline().strip()

if len(Frosty.CLIENT_ID) != 36:
    print(f" !! '{h}' expected first line to be exactly 36 chars, found{len(Frosty.CLIENT_ID)}",file=sys.stderr)

    sys.exit(1)

# Frosty.CLIENT_ID = 'foo'
fr = Frosty()
st = fr.getStationsInPolygon(test_coordinates)
el = fr.elements()
print(f" -- Found {len(st)}/{len(el)} stations/elements")