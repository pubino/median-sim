package median;

import java.awt.Graphics;
import java.lang.reflect.Field;
import java.util.Random;

/** Captures each estimate rendered by the original Median app. */
public final class MedianReference extends MedianCanvas {
    private final int sample;
    private int iteration;

    MedianReference(int sample) {
        this.sample = sample;
    }

    @Override public void paint(Graphics graphics) {
        if (iteration == 0) {
            for (int i = 0; i < n; i++) {
                System.out.println("POINT," + sample + "," + i + "," + p[i].x + "," + p[i].y);
            }
            System.out.println("CENTER," + sample + ",0," + xc + "," + yc + "," + xm + "," + ym);
        }
        System.out.println("ITERATE," + sample + "," + iteration + "," + xw + "," + yw);
        iteration++;
    }

    public static void main(String[] args) throws ReflectiveOperationException {
        Field field = Class.forName("java.lang.Math$RandomNumberGeneratorHolder")
            .getDeclaredField("randomNumberGenerator");
        field.setAccessible(true);
        Random random = (Random) field.get(null);
        int[] counts = {10, 7, 100};
        long[] seeds = {524, 0, 4294967295L};
        for (int sample = 0; sample < counts.length; sample++) {
            random.setSeed(seeds[sample]);
            new MedianReference(sample).mediate(counts[sample]);
        }
    }
}
