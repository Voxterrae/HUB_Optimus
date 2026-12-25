package org.voxterrae.optimus.phone.lab;
public final class TestSplitPolicy {
 static int count=0;
 static void check(boolean b){if(!b)throw new AssertionError("case "+(count+1));count++;}
 public static void main(String[] args){
  int[][] expect={{4,4},{6,4},{6,6},{8,4},{8,8},{6,4},{6,6},{8,4},{8,8},{4,4},{6,6},{8,4},{8,8},{4,4},{6,4}};
  for(int i=0;i<15;i++){int[] p=BenchmarkPolicy.pairAt(i);check(p[0]==expect[i][0]&&p[1]==expect[i][1]);}
  check(BenchmarkPolicy.allowedPair(4,4,1,-1,4,true,false));
  check(BenchmarkPolicy.allowedPair(1,1,1,-1,1,true,false));
  check(!BenchmarkPolicy.allowedPair(6,4,0,100,8,true,false));
  check(!BenchmarkPolicy.allowedPair(6,4,1,100,8,true,true));
  check(!BenchmarkPolicy.allowedPair(6,4,0,34,8,true,true));
  check(!BenchmarkPolicy.allowedPair(6,4,0,100,4,true,true));
  check(!BenchmarkPolicy.allowedPair(6,4,0,100,8,false,true));
  check(BenchmarkPolicy.allowedPair(6,4,0,35,6,true,true));
  check(!BenchmarkPolicy.allowedPair(8,4,0,100,6,true,true));
  check(BenchmarkPolicy.allowedPair(8,8,0,100,8,true,true));
  check(!BenchmarkPolicy.allowedPair(4,8,0,100,8,true,true));
  check(!BenchmarkPolicy.allowedPair(5,4,0,100,8,true,true));
  check(!BenchmarkPolicy.allowedPair(0,4,0,100,8,true,true));
  check(!BenchmarkPolicy.allowedPair(4,4,-1,100,8,true,true));
  check(!BenchmarkPolicy.allowedPair(4,4,2,100,8,true,true));
  check(!BenchmarkPolicy.allowedPair(6,4,0,-1,8,true,true));
  check(!BenchmarkPolicy.allowedPair(6,4,0,101,8,true,true));
  check(BenchmarkPolicy.selected(4,4,false,false,false));
  check(!BenchmarkPolicy.selected(6,4,false,false,false));
  check(BenchmarkPolicy.selected(6,6,true,false,false));
  check(!BenchmarkPolicy.selected(8,4,true,false,true));
  check(BenchmarkPolicy.selected(8,4,true,true,false));
  check(!BenchmarkPolicy.selected(8,8,true,true,false));
  check(BenchmarkPolicy.selected(8,8,true,false,true));
  check(!BenchmarkPolicy.selected(8,8,false,true,true));
  System.out.println(count+"/"+count+" split benchmark policy cases PASS");
 }
}
