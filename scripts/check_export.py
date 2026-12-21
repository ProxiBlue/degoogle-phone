"""Offline, count-only structural check of vCard or iCalendar exports."""
from pathlib import Path
from collections import Counter
import argparse
import sys

def inspect(path):
    stack=[]
    counts=Counter()
    previous=None
    def consume(line):
        if not line.strip():
            return
        head,sep,value=line.partition(b':')
        key=head.split(b';',1)[0].upper()
        if not sep:
            return
        if key==b'BEGIN':
            kind=value.strip().upper()
            if not stack and kind not in (b'VCARD',b'VCALENDAR'):
                raise ValueError('Unknown export container')
            if kind==b'VEVENT' and (not stack or stack[-1][0]!=b'VCALENDAR'):
                raise ValueError('Event outside calendar')
            stack.append((kind,Counter()))
        elif key==b'END':
            if not stack or value.strip().upper()!=stack[-1][0]:
                raise ValueError('Unmatched closing marker')
            kind,fields=stack.pop()
            if kind==b'VCARD':
                counts['cards']+=1
                counts['without_formatted_name']+=int(not fields[b'FN'])
                for field in ('TEL','EMAIL','PHOTO','NOTE','ORG'):
                    counts[field]+=fields[field.encode()]
            if kind==b'VEVENT':
                counts['events']+=1
                counts['missing_uid']+=int(not fields[b'UID'])
                counts['missing_start']+=int(not fields[b'DTSTART'])
                counts['recurring']+=int(bool(fields[b'RRULE'] or fields[b'RDATE']))
                counts['exceptions']+=int(bool(fields[b'RECURRENCE-ID']))
                counts['with_attendees']+=int(bool(fields[b'ATTENDEE']))
            if kind==b'VALARM':
                counts['alarms']+=1
        elif stack and value.strip():
            stack[-1][1][key.split(b'.')[-1]]+=1
    with path.open('rb') as source:
        for raw in source:
            line=raw.rstrip(b'\r\n')
            if previous is None:
                line=line.removeprefix(b'\xef\xbb\xbf')
            if line.startswith((b' ',b'\t')) and previous is not None:
                if len(previous)<4096:
                    previous+=line[1:4097]
                continue
            if previous is not None:consume(previous)
            previous=line
        if previous is not None:consume(previous)
    if stack or not (counts['cards'] or counts['events']):
        raise ValueError('Incomplete or empty export')
    return counts

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('exports',nargs='+',type=Path)
    args=parser.parse_args()
    try:
        for n,path in enumerate(args.exports,1):
            print('Export',n,dict(inspect(path)))
    except OSError:
        sys.exit('Unable to read export')
    except ValueError as error:
        sys.exit(str(error))
