package org.voxterrae.optimus.phone.lab;
import java.util.Arrays;
public final class TestBenchmarkPolicy {
 static void check(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args){
  check(Arrays.equals(BenchmarkPolicy.PROFILES,new int[]{1,2,4,6,8}));
  check(BenchmarkPolicy.REPEATS==3);
  check(BenchmarkPolicy.allowed(4,1,-1,4,true,false));
  check(!BenchmarkPolicy.allowed(4,-1,100,8,true,false));
  check(!BenchmarkPolicy.allowed(4,2,100,8,true,false));
  check(!BenchmarkPolicy.allowed(4,0,100,2,true,false));
  check(!BenchmarkPolicy.allowed(4,0,100,8,false,false));
  check(!BenchmarkPolicy.allowed(6,0,34,8,true,true));
  check(!BenchmarkPolicy.allowed(6,1,100,8,true,true));
  check(!BenchmarkPolicy.allowed(6,0,-1,8,true,true));
  check(!BenchmarkPolicy.allowed(6,0,100,8,true,false));
  check(BenchmarkPolicy.allowed(6,0,35,6,true,true));
  check(!BenchmarkPolicy.allowed(8,0,35,6,true,true));
  check(BenchmarkPolicy.allowed(8,0,35,8,true,true));
  check(!BenchmarkPolicy.allowed(10,0,100,12,true,true));
  check(BenchmarkPolicy.rate(2,100)==20000L);
  check(BenchmarkPolicy.rate(2,0)==-1L);
  check(BenchmarkPolicy.median(new long[]{9,1,3})==3);
  check(BenchmarkPolicy.median(new long[]{1,-1,4})==-1);
  check(BenchmarkPolicy.median(new long[]{1,2})==-1);
  System.out.println("20/20 benchmark policy host cases PASS");
 }
}
