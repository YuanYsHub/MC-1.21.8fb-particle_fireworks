// 用 ParticleDrawing 模组自己的发射器运行时执行函数里的命令 (见 pdsim.py)
import com.google.gson.JsonParser
import work.nekow.particledrawing.api.ParticleRecipe
import work.nekow.particledrawing.api.ParticleSeed
import work.nekow.particledrawing.animation.recipe.RecipeRuntime
import work.nekow.particledrawing.math.Vec3

fun main(args: Array<String>) {
    val ticks = args[0].split(",").map { it.toInt() }.toSortedSet()
    var failed = 0
    generateSequence { readlnOrNull() }.forEach { line ->
        val o = JsonParser.parseString(line).asJsonObject
        val name = o["name"].asString
        try {
            val n = o["count"].asInt
            val seeds = (0 until n).map { ParticleSeed(Vec3(0.0, 0.0, 0.0), u = if (n > 1) it.toDouble() / (n - 1) else 0.0) }
            val lets = LinkedHashMap<String, String>()
            o["lets"].asJsonArray.forEach { val p = it.asJsonArray; lets[p[0].asString] = p[1].asString }
            val out = LinkedHashMap<String, String>()
            o["out"].asJsonObject.entrySet().forEach { out[it.key] = it.value.asString }
            val recipe = ParticleRecipe(seeds = seeds, rate = n, maxAlive = n, lifetime = o["life"].asInt,
                lets = lets, birth = out, motion = out, emitFromTick = o["delay"].asInt)
            recipe.validate()
            val run = RecipeRuntime(recipe, burst = true)
            var born = 0
            for (t in 0..ticks.last()) {
                run.tick()
                val field = RecipeRuntime::class.java.declaredFields.first { it.name == "particles" }
                field.isAccessible = true
                @Suppress("UNCHECKED_CAST")
                val list = field.get(run) as List<RecipeRuntime.Particle>
                born = maxOf(born, list.size)
                if (t in ticks) list.forEach { p ->
                    val a = p.value("color.a")
                    if (p.alive && a > 0.03) println("$t ${o["x"].asDouble + p.x} ${o["y"].asDouble + p.y} ${o["z"].asDouble + p.z} " +
                        "${p.value("color.r")} ${p.value("color.g")} ${p.value("color.b")} $a ${o["size"].asDouble}")
                }
            }
            System.err.println("ok $name born=$born")
        } catch (e: Throwable) {
            failed++
            System.err.println("FAIL $name $e ${e.cause ?: ""}")
        }
    }
    System.err.println("failed=$failed")
}
