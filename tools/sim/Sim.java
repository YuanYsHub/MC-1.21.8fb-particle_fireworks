// 用 AnotherColorBlock 自带的表达式引擎模拟 rgbaparameter, 运动规则照抄 ParticleMixin.customMove。
// 输入每行: cx cy cz begin end step age expr speedExpr (制表符分隔); 参数: 输出刻数列表
import com.noone.particleex.util.*;
import java.io.*;
import java.util.*;

public class Sim {
    static class P { double x, y, z, cx, cy, cz, r, g, b, a, t; int age; IExecutable e; }
    public static void main(String[] args) throws Exception {
        Set<Integer> want = new TreeSet<>();
        for (String s : args[0].split(",")) want.add(Integer.parseInt(s));
        List<P> ps = new ArrayList<>();
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in, "UTF-8"));
        for (String line; (line = in.readLine()) != null; ) {
            String[] f = line.split("\t");
            IExecutable init = ExpressionUtil.parse(f[7]);
            ParticleStruct d = init.getData();
            for (double t = Double.parseDouble(f[3]); t <= Double.parseDouble(f[4]); t += Double.parseDouble(f[5])) {
                d.t = t; init.invoke();
                P p = new P();
                p.cx = Double.parseDouble(f[0]); p.cy = Double.parseDouble(f[1]); p.cz = Double.parseDouble(f[2]);
                p.x = p.cx + d.x; p.y = p.cy + d.y; p.z = p.cz + d.z;
                p.r = d.cr; p.g = d.cg; p.b = d.cb; p.a = d.alpha;
                p.age = Integer.parseInt(f[6]); p.e = ExpressionUtil.parse(f[8]);
                ps.add(p);
            }
        }
        int last = Collections.max(want);
        for (int tick = 0; tick <= last; tick++) {
            for (P p : ps) {
                if (tick >= p.age) continue;
                ParticleStruct d = p.e.getData();
                double ox = p.x - p.cx, oy = p.y - p.cy, oz = p.z - p.cz;
                if (p.t == 0) {
                    d.cx = p.cx; d.cy = p.cy; d.cz = p.cz; d.dx = ox; d.dy = oy; d.dz = oz;
                    d.ddis = Math.sqrt(ox*ox + oy*oy + oz*oz);
                    d.ds1 = Math.atan2(oz, ox); d.ds2 = Math.atan2(oy, Math.hypot(ox, oz));
                }
                d.vx = d.vy = d.vz = Double.NaN;
                d.x = ox; d.y = oy; d.z = oz; d.cr = p.r; d.cg = p.g; d.cb = p.b; d.alpha = p.a;
                d.t = p.t; p.t += 1;
                p.e.invoke();
                if (d.vx == d.vx || d.vy == d.vy || d.vz == d.vz) {
                    p.x += d.vx == d.vx ? d.vx : 0; p.y += d.vy == d.vy ? d.vy : 0; p.z += d.vz == d.vz ? d.vz : 0;
                }
                p.r = d.cr; p.g = d.cg; p.b = d.cb; p.a = d.alpha;
                if (want.contains(tick) && p.a > 0.02)
                    System.out.printf("%d %.3f %.3f %.3f %.3f %.3f %.3f %.3f%n", tick, p.x, p.y, p.z, p.r, p.g, p.b, Math.min(1, p.a));
            }
        }
        System.err.println("particles " + ps.size());
    }
}
