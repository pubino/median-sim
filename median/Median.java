package median;

import java.awt.*;
import java.awt.event.*;
import java.awt.image.*;
import java.util.*;
import java.io.*;
import java.text.*;

import myutil.*;

public class Median extends Panel implements ActionListener, SimApp
{
	TextField N;
	Button MediateButton;

	MedianCanvas mc;

        public static void main(String[] args) {
                new AppletFrame(new Median(), 350, 450);
        }

	public void init()
	{
	    setLayout(new FlowLayout(FlowLayout.LEFT));
	    setBackground(Color.white);

	    N  = new TextField("10", 5);
	    mc = new MedianCanvas();
	    add(new Label("n:")); add(N);
	    add(MediateButton = new Button("Mediate"));
	    add(mc);

	    MediateButton.addActionListener(this);

	    mc.setSize(300,300);
	}

	public void start() {
		// No-op for this simulation
	}

        public void actionPerformed(ActionEvent e)
        {
	        if (e.getSource() == MediateButton) {
			int    n = SL.atoi(N.getText());
			mc.mediate(n);
                }
        }
}

class Point
{
	public double x;
	public double y;
}

class MedianCanvas extends Canvas
{
	final double radius = 0.01;

	int n;
	double xc=0, yc=0;
	double xw=0, yw=0;
	double xm=0, ym=0;
	Point[] p;

	public MedianCanvas()
	{
		p = new Point[100];
		for (int j=0; j<100; j++) p[j] = new Point();
	}

	public void mediate(int N)
	{
		n = N;
		genRand();
		centroid();
		median();
		weisfeld();
	}

	void median()
	{
		double[] data = new double[n];

		for (int j=0; j<n; j++) {
			data[j] = p[j].x;
		}

		qsort(data,0,n-1);

		if (n%2 == 0) {
			xm = (data[n/2 - 1] + data[n/2])/2;
		} else {
			xm = data[n/2];
		}

		for (int j=0; j<n; j++) {
			data[j] = p[j].y;
		}
		qsort(data,0,n-1);
		if (n%2 == 0) {
			ym = (data[n/2 - 1] + data[n/2])/2;
		} else {
			ym = data[n/2];
		}
	}

	void weisfeld()
	{
		int j, k;

		xw=xc;
		yw=yc;

		paint(getGraphics());
                try { Thread.sleep(350); } catch(InterruptedException ie){}
		for (k=0; k<10; k++) {
		    double numx=0, numy=0, den=0;
		    for (j=0; j<n; j++) {
			double xdiff=p[j].x - xw;
			double ydiff=p[j].y - yw;
			double dist=Math.sqrt( xdiff*xdiff + ydiff*ydiff );

			numx += p[j].x/dist;
			numy += p[j].y/dist;
			den += 1/dist;
		    }
		    xw = numx/den;
		    yw = numy/den;

		    paint(getGraphics());
                    try { Thread.sleep(150); } catch(InterruptedException ie){}
		}
	}

	void centroid()
	{
		int j;

		xc=0;
		yc=0;
		for (j=0; j<n; j++) {
		    xc += p[j].x;
		    yc += p[j].y;
		}
		xc /= n;
		yc /= n;

	}

	void genRand()
	{
		int j;
		double max;

		for (j=0; j<n; j++) {
			double radius = Math.tan((Math.random()-0.5)*Math.PI);
			double theta  = Math.random()*2*Math.PI;
			p[j].x = radius*Math.cos(theta);
			p[j].y = radius*Math.sin(theta);
		}
		max = 0;
		for (j=0; j<n; j++) {
			if (Math.abs(p[j].x) > max) {
				max = Math.abs(p[j].x);
			}
			if (Math.abs(p[j].y) > max) {
				max = Math.abs(p[j].y);
			}
		}
		max *= 2;
		for (j=0; j<n; j++) {
			p[j].x /= max;
			p[j].y /= max;
		}
	}

	public void paint (Graphics g)
	{
		int j;

	        GL.ginit(getGraphics(), getSize().width, getSize().height,
				this);

                GL.ortho2( -0.51, 0.51, -0.51, 0.51 );

		GL.color(Color.white);
		GL.clear();

		GL.color(Color.black);
		for (j=0; j<n; j++) {
			GL.move2(p[j].x, p[j].y);
			GL.draw2(xw, yw);
		}

		GL.color(Color.red);
		for (j=0; j<n; j++) {
			GL.circf(p[j].x, p[j].y, radius);
		}

		GL.color(Color.orange);
		GL.circf( xm, ym, radius );
		GL.color(Color.green);
		GL.circf( xw, yw, radius );
		GL.color(Color.blue);
		GL.circf( xc, yc, radius );

		GL.swapbuffers();
	}

	void qsort(double[] data, int left, int right)
	{
	    int i, last;

	    if (left >= right) return;
	    swap(data, left, (left+right)/2);
	    last = left;
	    for (i=left+1; i<=right; i++) {
		if (data[i] < data[left]) {
		    last++;
		    swap(data, last, i);
		}
	    }
	    swap(data, left, last);
	    qsort(data, left, last-1);
	    qsort(data, last+1, right);
	}

	void swap(double[] data, int i, int j)
	{
	    double tmp;

	    tmp = data[j];
	    data[j] = data[i];
	    data[i] = tmp;
	}
}
