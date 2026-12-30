package com.newsproject.bft;

import java.io.File;
import java.io.IOException;
import org.jfree.chart.ChartFactory;
import org.jfree.chart.ChartUtils;
import org.jfree.chart.JFreeChart;
import org.jfree.chart.renderer.category.BarRenderer;
import org.jfree.chart.renderer.category.StandardBarPainter;
import org.jfree.data.category.DefaultCategoryDataset;

final class Graficas {
    private Graficas() { }

    static void barras(DefaultCategoryDataset datos, String titulo, File destino) throws IOException {
        JFreeChart g = ChartFactory.createBarChart(titulo, "Nodos bizantinos (f)", "Rondas correctas (%)", datos);
        g.getCategoryPlot().getRangeAxis().setRange(0, 105);
        BarRenderer r = (BarRenderer) g.getCategoryPlot().getRenderer();
        r.setBarPainter(new StandardBarPainter());
        r.setShadowVisible(false);
        ChartUtils.saveChartAsPNG(destino, g, 900, 500);
    }
}
