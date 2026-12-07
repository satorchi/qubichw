#!/usr/bin/env python3
'''
$Id: do_bias_variation_acquisition.py
$auth: Steve Torchinsky <satorchi@apc.in2p3.fr>
$created: Mon 07 Dec 2026 07:57:51 CET
$license: GPLv3 or later, see https://www.gnu.org/licenses/gpl-3.0.txt

          This is free software: you are free to change and
          redistribute it.  There is NO WARRANTY, to the extent
          permitted by law.

do an acquisition without changing the pointing and vary the bias periodically
requested by Lucas Merlo, November 2026

OPTIONS:
         title                : additional text to be added to title: bias_variation
         comment              : free text for a comment
         Voffset              : bias value
         Vdelta               : change in bias value for the "off" duration (default -0.3)
         off_duration         : duration of "off" time in seconds (default 30)
         on_duration          : duration of "on" time in seconds (default 180)
         duration             : total duration of the acquisition in seconds (default: keeping going and end manually)
         Tbath                : bath temperature
         PID                  : flux lock look PID settings (list of 3 values)
         



'''
import sys
from time import sleep
import datetime as dt
UTC = dt.timezone.utc
from datetime import timedelta
from satorchipy.utilities import parseargs
from satorchipy.datefunctions import utcnow
from pystudio import pystudio
from qubichk.utilities import printmsg, assign_logfile
logfile = assign_logfile('pystudio_log.txt')


parameterList = ['Voffset',
                 'Vdelta',
                 'duration',
                 'off_duration',
                 'on_duration',
                 'Tbath',
                 'PID',
                 'comment',
                 'title',
                 ]
options = parseargs(sys.argv,expected_args=parameterList)

# default arguments
asicNum = [1,2]
if options['title'] is None:
    dataset_name = 'bias_variation'
else:
    dataset_name = 'bias_variation_%s' % options['title']

if options['off_duration'] is None:
    off_duration = 30
else:
    off_duration = options['off_duration']

if options['on_duration'] is None:
    on_duration = 180
else:
    on_duration = options['on_duration']

if options['Voffset'] is None:
    Voffset = 3.0
else:
    Voffset = options['Voffset']

if options['Vdelta'] is None:
    Vdelta = -0.3
else:
    Vdelta = options['Vdelta']
    


if options['comment'] is None:
    comment = 'bias variation acquisition sent by pystudio'
else:
    comment = options['comment']


def cli():
    Vbias_on = Voffset
    Vbias_off = Voffset + Vdelta
    

    # setup and start the acquisition
    dispatcher = pystudio()
    ack = dispatcher.subscribe_dispatcher()
    ack = dispatcher.start_observation(Voffset=options['Voffset'],
                                       Tbath=options['Tbath'],
                                       PID=options['PID'],
                                       comment=comment,
                                       title=dataset_name
                                       )
    start_time = utcnow()
    if options['duration'] is None:
        end_time = start_time + timedelta(days=365)
    else:
        end_time =start_time + timedelta(seconds=options['duration'])

    now = utcnow()
    
    while now < end_time:

        sleep(on_duration)

        ack = dispatcher.send_TESDAC_CONTINUOUS(asicNum,Vbias_off)
        sleep(off_duration)

        ack = dispatcher.send_TESDAC_CONTINUOUS(asicNum,Vbias_on)

        now = utcnow()
    

if __name__=='__main__':
    cli()
        
