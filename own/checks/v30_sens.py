chem=3355599588.3155375/244110468.36
inv=2076774.233715282/60112.0
dqi=24439463583672.93/307598800549.546
def gm(c=1,i=1,d=1): return ((chem*c)*(inv*i)*(dqi*d))**(1/3)
print(f"ratios chem {chem:.3f} inv {inv:.3f} dqi {dqi:.3f}; GM {gm():.5f}")
for q in (35,34,33,32,30): print(f"invsqrt Q 36->{q}: {gm(i=36/q):.4f}")
for q in (890,880,870,860,850,840): print(f"dqi Q 900->{q}: {gm(d=(900/q)**2):.4f}")
for q in (400,395,390,380): print(f"chem Q 405->{q}: {gm(c=405/q):.4f}")
print("break-even trades: 1 invsqrt qubit = %.1f%% of invsqrt C; 1 dqi qubit = %.0f dqi Toffolis; 1 chem qubit = %.2f%% of chem T*lambda" % (100/35, 316094*(1-(899/900)**2), 100/404))
