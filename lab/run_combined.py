from run_audit import paired
if __name__ == '__main__':
    paired('combined','combined',30000,'cil:medidas_cnmc:300',3,offset=500)
    paired('combined','writer',3500,'cil:medidas_ree:50-missing',1,offset=500)
    paired('combined','writer',3500,'upr:medidas_cnmc:50-missing',1,offset=500)
    paired('combined','daily',18000,'p1:DATETIME_MASK:48:busy',2,offset=500)
    paired('combined','daily',18000,'mcil345qh:DATETIME_HOUR_MASK:48:shuffled',2,offset=500)
    paired('combined','balances',14000,'mcil345qh:signed',2,offset=500)
