import datetime as D
def anniv(d):
  try:return d.replace(year=d.year+1)
  except ValueError:return D.date(d.year+1,3,1)
