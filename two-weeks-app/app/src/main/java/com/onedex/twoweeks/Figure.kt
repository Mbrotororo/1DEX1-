package com.onedex.twoweeks

import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.lerp
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.withTransform
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.sqrt

private fun p(x: Number, y: Number) = Offset(x.toFloat(), y.toFloat())

/** Поза в поле 100×100, пол на y = 92. Локти и колени считаются по длине костей. */
private data class Pose(
    val neck: Offset, val hip: Offset,
    val handL: Offset, val handR: Offset, val footL: Offset, val footR: Offset,
)

/** Направления, в которые сгибаются локти и колени. */
private data class Move(
    val a: Pose, val b: Pose, val periodMs: Int,
    val elbowL: Offset, val elbowR: Offset, val kneeL: Offset, val kneeR: Offset,
    val wall: Boolean = false, val front: Boolean = false,
)

private val LEFT = p(-1, 0)
private val RIGHT = p(1, 0)
private val UP = p(0, -1)
private val DOWN = p(0, 1)
private const val UPPER_ARM = 12f
private const val FOREARM = 12f
private const val THIGH = 17.5f
private const val SHIN = 17.5f

private val stand = Pose(p(50, 31), p(50, 57), p(40, 53), p(60, 53), p(44, 92), p(56, 92))

private fun side(a: Pose, b: Pose, ms: Int, wall: Boolean = false, elbow: Offset = LEFT) =
    Move(a, b, ms, elbow, elbow, RIGHT, RIGHT, wall)

private fun moveFor(e: Exercise): Move = when (e) {
    Exercise.MARCH -> Move(
        stand.copy(footL = p(45, 77), handL = p(39, 52), handR = p(60, 34)),
        stand.copy(footR = p(55, 77), handL = p(40, 34), handR = p(61, 52)),
        900, LEFT, RIGHT, LEFT, RIGHT, front = true,
    )
    Exercise.JACK -> Move(
        stand, Pose(p(50, 30), p(50, 56), p(31, 12), p(69, 12), p(34, 90), p(66, 90)),
        900, LEFT, RIGHT, LEFT, RIGHT, front = true,
    )
    Exercise.SQUAT -> side(
        Pose(p(50, 31), p(50, 57), p(70, 42), p(72, 43), p(49, 92), p(53, 92)),
        Pose(p(53, 54), p(38, 76), p(75, 55), p(77, 56), p(49, 92), p(53, 92)), 2600, elbow = DOWN,
    )
    Exercise.DEEP_SQUAT -> side(
        Pose(p(50, 59), p(37, 82), p(66, 68), p(68, 69), p(48, 92), p(52, 92)),
        Pose(p(51, 58), p(37, 81), p(66, 67), p(68, 68), p(48, 92), p(52, 92)), 3600, elbow = DOWN,
    )
    Exercise.WALL_SIT -> side(
        Pose(p(39, 49), p(39, 75), p(53, 71), p(55, 72), p(55, 92), p(58, 92)),
        Pose(p(39, 48.4), p(39, 75), p(53, 71), p(55, 72), p(55, 92), p(58, 92)), 3000, wall = true, elbow = DOWN,
    )
    Exercise.LUNGE -> side(
        Pose(p(50, 31), p(50, 57), p(47, 58), p(54, 58), p(49, 92), p(52, 92)),
        Pose(p(48, 47), p(48, 73), p(47, 73), p(53, 73), p(24, 90), p(64, 92)), 2800,
    )
    Exercise.PUSHUP -> Move(
        Pose(p(70, 68), p(46, 78), p(69, 92), p(72, 92), p(11, 90), p(12, 91)),
        Pose(p(73, 83), p(47, 86), p(69, 92), p(72, 92), p(11, 90), p(12, 91)),
        2400, LEFT, LEFT, DOWN, DOWN,
    )
    Exercise.KNEE_PUSHUP -> Move(
        Pose(p(72, 68), p(49, 80), p(71, 92), p(74, 92), p(20, 80), p(22, 81)),
        Pose(p(75, 83), p(49, 86), p(71, 92), p(74, 92), p(20, 80), p(22, 81)),
        2600, LEFT, LEFT, DOWN, DOWN,
    )
    Exercise.PLANK -> Move(
        Pose(p(70, 77), p(45, 81), p(81, 91), p(83, 92), p(10, 90), p(11, 91)),
        Pose(p(70, 76.4), p(45, 80.4), p(81, 91), p(83, 92), p(10, 90), p(11, 91)),
        3200, DOWN, DOWN, DOWN, DOWN,
    )
    Exercise.SIDE_PLANK_L, Exercise.SIDE_PLANK_R -> Move(
        Pose(p(67, 71), p(43, 80), p(79, 91), p(70, 47), p(9, 91), p(10, 88)),
        Pose(p(67, 70.4), p(43, 79), p(79, 91), p(70, 46.4), p(9, 91), p(10, 88)),
        3200, DOWN, RIGHT, DOWN, DOWN,
    )
    Exercise.LEG_RAISE -> Move(
        Pose(p(26, 86), p(52, 87), p(47, 91), p(49, 91), p(86, 86), p(87, 87)),
        Pose(p(26, 86), p(52, 87), p(47, 91), p(49, 91), p(56, 53), p(58, 53)),
        2800, UP, UP, UP, UP,
    )
    Exercise.BRIDGE -> Move(
        Pose(p(24, 87), p(50, 88), p(46, 92), p(48, 92), p(69, 92), p(72, 92)),
        Pose(p(24, 87), p(48, 75), p(46, 92), p(48, 92), p(69, 92), p(72, 92)),
        2600, UP, UP, UP, UP,
    )
    Exercise.FOLD -> side(
        Pose(p(66, 72), p(45, 58), p(58, 91), p(61, 92), p(48, 92), p(51, 92)),
        Pose(p(64, 75), p(45, 58), p(55, 92), p(58, 92), p(48, 92), p(51, 92)), 4000, elbow = RIGHT,
    )
    Exercise.CHILD -> Move(
        Pose(p(60, 83), p(35, 79), p(82, 90), p(84, 91), p(29, 91), p(31, 91)),
        Pose(p(61, 84), p(35, 80), p(83, 90), p(85, 91), p(29, 91), p(31, 91)),
        4000, DOWN, DOWN, RIGHT, RIGHT,
    )
}

private fun bend(from: Offset, to: Offset, l1: Float, l2: Float, pole: Offset): Pair<Offset, Offset> {
    val delta = to - from
    val raw = delta.getDistance().coerceAtLeast(0.01f)
    val d = raw.coerceIn(kotlin.math.abs(l1 - l2) + 0.1f, l1 + l2 - 0.05f)
    val dir = delta / raw
    val along = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    val h = sqrt((l1 * l1 - along * along).coerceAtLeast(0f))
    val n = Offset(-dir.y, dir.x).let { if (it.x * pole.x + it.y * pole.y < 0) -it else it }
    return from + dir * along + n * h to from + dir * d
}

/** Человечек выполняет упражнение; [strength] от 0 до 1 делает его крепче. */
@Composable
fun Figure(exercise: Exercise?, strength: Float, modifier: Modifier = Modifier, moving: Boolean = true) {
    val move = exercise?.let(::moveFor) ?: Move(
        stand, stand.copy(neck = p(50, 30.4), handL = p(39.5, 52.6), handR = p(60.5, 52.6)),
        3600, LEFT, RIGHT, LEFT, RIGHT, front = true,
    )
    val phase by rememberInfiniteTransition(label = "figure").animateFloat(
        0f, 1f, infiniteRepeatable(tween(move.periodMs, easing = LinearEasing), RepeatMode.Restart), label = "phase",
    )
    Canvas(modifier) {
        val t = if (moving) ((1 - cos(phase * 2 * PI)) / 2).toFloat() else 0f
        drawFigure(move, t, strength, mirror = exercise == Exercise.SIDE_PLANK_R)
    }
}

private fun DrawScope.drawFigure(move: Move, t: Float, strength: Float, mirror: Boolean) {
    val s = size.minDimension / 100f
    withTransform({
        translate((size.width - 100 * s) / 2, (size.height - 100 * s) / 2)
        scale(if (mirror) -s else s, s, Offset.Zero)
        if (mirror) translate(-100f, 0f)
    }) {
        val (a, b) = move.a to move.b
        val neck = lerp(a.neck, b.neck, t)
        val hip = lerp(a.hip, b.hip, t)
        val spine = (neck - hip).let { it / it.getDistance() }
        val shoulder = neck - spine * 2f
        val near = Color(0xFFF7F6F2)
        val far = if (move.front) near else Color(0xFFBFC3C4)

        if (move.wall) drawLine(Color(0xFF6B7278), p(30, 6), p(30, 93), 3f)
        drawLine(Color(0xFF6B7278), p(4, 95.5), p(96, 95.5), 1.2f, StrokeCap.Round)

        val arm = 5.5f + 2.6f * strength
        val leg = 7f + 1.8f * strength
        // Торс расширяется к плечам, и сильнее с каждым пройденным днём.
        val n = Offset(-spine.y, spine.x)
        val top = (if (move.front) 5f else 4f) + 3.4f * strength
        val waist = 3.2f + 0.6f * strength
        // Анфас руки и ноги растут по бокам, в профиль из одной точки.
        val armSide = if (move.front) Offset(top, 0f) else Offset.Zero
        val legSide = if (move.front) Offset(3.4f, 0f) else Offset.Zero
        fun limb(from: Offset, to: Offset, l1: Float, l2: Float, pole: Offset, w: Float, c: Color) {
            val (joint, end) = bend(from, to, l1, l2, pole)
            val path = Path().apply { moveTo(from.x, from.y); lineTo(joint.x, joint.y); lineTo(end.x, end.y) }
            drawPath(path, INK, style = Stroke(w + 2.4f, cap = StrokeCap.Round, join = StrokeJoin.Round, pathEffect = SOFT))
            drawPath(path, c, style = Stroke(w, cap = StrokeCap.Round, join = StrokeJoin.Round, pathEffect = SOFT))
        }
        limb(hip - legSide, lerp(a.footL, b.footL, t), THIGH, SHIN, move.kneeL, leg, far)
        limb(shoulder - armSide, lerp(a.handL, b.handL, t), UPPER_ARM, FOREARM, move.elbowL, arm, far)
        limb(hip + legSide, lerp(a.footR, b.footR, t), THIGH, SHIN, move.kneeR, leg, near)

        val torso = Path().apply {
            (shoulder + n * top).let { moveTo(it.x, it.y) }
            listOf(hip + n * waist, hip - n * waist, shoulder - n * top).forEach { lineTo(it.x, it.y) }
            close()
        }
        drawPath(torso, INK, style = Stroke(6.4f, join = StrokeJoin.Round))
        drawPath(torso, near, style = Stroke(4f, join = StrokeJoin.Round))
        drawPath(torso, near)

        val head = neck + spine * 9f
        drawCircle(INK, 9.2f, head)
        drawCircle(near, 8f, head)
        limb(shoulder + armSide, lerp(a.handR, b.handR, t), UPPER_ARM, FOREARM, move.elbowR, arm, near)
    }
}

private val INK = Color(0xFF14171A)
private val SOFT = PathEffect.cornerPathEffect(5f)
