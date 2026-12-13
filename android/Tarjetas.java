import java.awt.*;
import java.awt.image.BufferedImage;
import javax.imageio.ImageIO;
import java.io.File;

class Tarjetas {
    public static void main(String[] args) throws Exception {
        String[] ids={"netflix","disney","spotify","youtube","music","retos","lecturas"};
        String[] titles={"Netflix","Disney+","Spotify","YouTube","YouTube Music","Retos","Lecturas"};
        int[] colors={0xb31735,0x164599,0x078351,0xcd302e,0x862053,0x4755b9,0x077881};
        File dir=new File("android/res/drawable-xhdpi");dir.mkdirs();
        for(int i=0;i<ids.length;i++){
            BufferedImage im=new BufferedImage(320,180,BufferedImage.TYPE_INT_RGB);
            Graphics2D g=im.createGraphics();
            g.setRenderingHint(RenderingHints.KEY_ANTIALIASING,RenderingHints.VALUE_ANTIALIAS_ON);
            Color c=new Color(colors[i]);
            g.setPaint(new GradientPaint(320,0,c,0,195,new Color(0x0d172a)));
            g.fillRect(0,0,320,180);
            g.setColor(new Color(255,255,255,19));g.fillOval(194,-112,247,247);
            g.setColor(new Color(255,255,255,22));g.fillOval(240,-72,205,205);
            g.setColor(new Color(0xffd28b));g.fillPolygon(new int[]{23,23,39},new int[]{24,43,33},3);
            g.setFont(new Font("DejaVu Sans",Font.BOLD,16));
            g.drawString(i==3?"FAMILY TV   /   DEMO":"FAMILY TV",48,40);
            g.setColor(Color.WHITE);
            int size=49;
            do {g.setFont(new Font("DejaVu Sans",Font.BOLD,size--));}while(g.getFontMetrics().stringWidth(titles[i])>274);
            g.drawString(titles[i],21,111);
            g.setFont(new Font("DejaVu Sans",Font.PLAIN,19));
            g.drawString(i==6?"Fábulas y preguntas":i==5?"Matemática y lógica":"Elegí un desafío",23,151);
            g.dispose();ImageIO.write(im,"png",new File(dir,"ftv_"+ids[i]+".png"));
        }
    }
}
