import sympy as s
x = s.symbols('x', real=True)
a, b = s.symbols('a b', positive=True)
qab = 3*(a+b)+5*a*b/(a+b)
phi = [s.Rational(1,4)+x/100, s.Rational(1,5)-x/50,
       s.Rational(1,5)+3*x/100, s.Rational(7,20)-x/50]
q = qab.subs({a:phi[2], b:phi[3]})
gam = [s.diff(qab,a).subs({a:phi[2],b:phi[3]}),
       s.diff(qab,b).subs({a:phi[2],b:phi[3]})]
pE = 7+x
p = [pE,pE,pE+gam[0],pE+gam[1]]
rb = [2+x,3+x/2,1+x/3,4+x/4]
rho = [phi[i]*rb[i] for i in range(4)]
vS = 1+x/5
v = [vS,vS,vS+(1+x)/3,vS-(2-x)/4]
u = [vi-vS for vi in v]
c, psi = [-2,1,3,-2], [11,5,3,7]
z = x+s.Rational(1,7)
tau_t = vS**2/2-vS*z
Delta = [tau_t+v[i]*z-v[i]**2/2 for i in range(4)]
L = [Delta[i]+p[i]/rb[i] for i in range(4)]
sigma = [phi[0]*(2+x),phi[1]*(1+x*x),0,0]
T = [sigma[i]-phi[i]*p[i]+(q if i==0 else 0) for i in range(4)]
r = [p[i]*s.diff(phi[i],x)-(s.diff(q,x) if i==0 else 0)
     for i in range(4)]
bf = [2*u[2]+3*u[3],0,-2*u[2],-3*u[3]]
Dphi = [s.Rational(1,13),-s.Rational(1,17),s.Rational(1,19),
        -s.Rational(1,13)+s.Rational(1,17)-s.Rational(1,19)]
Drb = [(c[i]-rho[i]*s.diff(v[i],x)
        -rb[i]*(Dphi[i]+u[i]*s.diff(phi[i],x)))/phi[i]
       for i in range(4)]
Dq = gam[0]*Dphi[2]+gam[1]*Dphi[3]
Free = sum(sigma[i]*s.diff(v[i],x)+phi[i]*p[i]/rb[i]*Drb[i]
           +psi[i]*c[i] for i in range(4))+Dq+q*s.diff(vS,x)
mu = [psi[i]+p[i]/rb[i] for i in range(4)]
assert s.cancel(sum(r)) == 0
assert s.cancel(Free-sum(T[i]*s.diff(v[i],x)-r[i]*v[i]
                        +mu[i]*c[i] for i in range(4))) == 0
Kin = sum(v[i]*(s.diff(T[i],x)+r[i]+bf[i]+c[i]*(z-v[i]))
          +c[i]*v[i]**2/2 for i in range(4))
Pflux = sum(T[i]*v[i] for i in range(4))
Ddrag = -sum(bf[i]*v[i] for i in range(4))
Drxn = -sum(c[i]*(psi[i]+L[i]) for i in range(4))
assert s.cancel(Free+Kin-s.diff(Pflux,x)+Ddrag+Drxn) == 0
obs = sum(phi[i]*p[i]*u[i]*s.diff(rb[i],x)/rb[i] for i in range(4))
parentR = sum(sigma[i]*s.diff(v[i],x)
              +phi[i]*p[i]/rb[i]*(Drb[i]-u[i]*s.diff(rb[i],x))
              +(p[i]-pE)*Dphi[i]-L[i]*c[i] for i in range(4))+Ddrag
physicalR = sum(T[i]*s.diff(v[i],x)-r[i]*v[i]-Delta[i]*c[i]
                for i in range(4))+Ddrag
assert s.cancel(physicalR-parentR-q*s.diff(vS,x)-obs) == 0
assert s.cancel(sum(c[i]*(psi[i]+L[i])
                    -c[i]*(mu[i]+z*v[i]-v[i]**2/2)
                    for i in range(4))) == 0
assert s.cancel(Ddrag-(2*u[2]**2+3*u[3]**2)) == 0
for name, expr in [('q',q),('Ddrag',Ddrag),('Drxn',Drxn),
                   ('density observer correction',obs),
                   ('capillary compression power',q*s.diff(vS,x))]:
    print(name, float(expr.subs(x,s.Rational(1,2))))
