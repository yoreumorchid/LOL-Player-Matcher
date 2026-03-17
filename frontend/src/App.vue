<template>
  <div
    class="min-h-screen relative overflow-hidden bg-match-gradient flex flex-col items-center justify-center px-4 py-10"
  >
    <div
      class="pointer-events-none absolute -top-28 -left-24 h-72 w-72 rounded-full bg-azur/20 blur-3xl animate-orb"
    ></div>
    <div
      class="pointer-events-none absolute -bottom-24 -right-20 h-80 w-80 rounded-full bg-ember/20 blur-3xl animate-orb-slow"
    ></div>
    <div
      class="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_center,rgba(255,255,255,0.06)_0,transparent_55%)] opacity-40"
    ></div>

    <header class="mb-10 text-center">
      <h1
        class="title-text max-w-[92vw] px-2 text-4xl sm:text-5xl md:text-6xl font-black italic tracking-tight text-transparent bg-clip-text bg-gradient-to-r from-ember via-white to-azur leading-tight"
      >
        匹配真心肝
      </h1>
      <p class="mt-3 text-xs sm:text-sm text-ash/80 tracking-[0.35em]">
        PRO MATCHING SYSTEM
      </p>
    </header>

    <div v-if="uiState === 'input'" class="w-full max-w-xl space-y-6">
      <div class="relative group rounded-2xl border border-white/10 bg-steel/40 p-5 backdrop-blur">
        <div
          class="absolute -inset-0.5 pointer-events-none rounded-2xl bg-azur/20 blur opacity-40 group-hover:opacity-80 transition duration-500"
        ></div>
        <label class="text-xs uppercase tracking-[0.3em] text-ash/70"
          >你的风格画像</label
        >
        <textarea
          v-model="userInput"
          class="mt-3 w-full h-32 bg-black/40 border border-white/10 rounded-xl p-4 text-white focus:border-ember outline-none transition-all resize-none placeholder:text-ash/50"
          placeholder="请输入你的游戏风格 / 个人性格，例如：强势对线、喜欢运营、性格稳健"
        ></textarea>
      </div>

      <button
        @click="startMatching"
        class="group w-full bg-gradient-to-r from-ember to-azur text-black font-black py-4 uppercase tracking-[0.3em] rounded-2xl border border-white/10 hover:scale-[1.01] transition-all active:scale-95"
      >
        <span class="inline-flex items-center justify-center gap-2">
          匹配
          <span class="text-xs text-black/70">启动</span>
        </span>
      </button>
    </div>

    <div
      v-if="uiState === 'shuffling'"
      class="relative h-72 w-52 flex items-center justify-center"
    >
      <div
        v-for="i in 6"
        :key="i"
        class="shuffle-card absolute inset-0 rounded-2xl border border-white/15 bg-gradient-to-br from-steel to-black shadow-[0_20px_40px_rgba(0,0,0,0.4)]"
        :style="{ '--i': i, '--dir': i % 2 === 0 ? 1 : -1 }"
      >
        <div class="h-full w-full rounded-2xl bg-scanline"></div>
      </div>
      <div class="absolute -bottom-16 text-center">
        <p class="text-ember font-bold tracking-[0.3em] text-sm">
          正在洗牌...
        </p>
        <p class="mt-2 text-xs text-ash/70">解析选手数据库与标签向量</p>
      </div>
    </div>

    <div
      v-if="uiState === 'result'"
      @click="reset"
      class="perspective-1000 cursor-pointer"
    >
      <div
        class="relative w-[320px] sm:w-[360px] h-[470px] transition-transform duration-1000 transform-style-3d"
        :class="{ 'rotate-y-180': isFlipped }"
      >
        <div
          class="absolute inset-0 backface-hidden bg-gradient-to-br from-azur/30 to-black border border-white/15 rounded-3xl flex flex-col items-center justify-center shadow-[0_0_40px_rgba(111,211,255,0.2)]"
        >
          <div class="text-6xl text-ember font-black italic opacity-60">
            ?
          </div>
          <div
            class="mt-4 text-[10px] text-ember tracking-[0.5em] font-bold"
          >
            MATCHED
          </div>
        </div>

        <div
          class="absolute inset-0 backface-hidden rotate-y-180 bg-steel/90 border border-white/15 rounded-3xl overflow-hidden shadow-[0_0_50px_rgba(255,179,71,0.25)]"
        >
          <div
            class="h-2/5 bg-gradient-to-b from-ember/30 to-transparent flex flex-col items-center justify-center relative"
          >
            <div
              class="text-6xl font-black italic opacity-10 absolute top-4 select-none"
            >
              {{ primaryPlayer?.id }}
            </div>
            <div class="z-10 text-center px-4">
              <div
                class="text-[10px] text-ember font-bold tracking-widest mb-1"
              >
                PRO PLAYER
              </div>
              <div
                class="text-3xl font-black tracking-tighter italic text-white"
              >
                {{ primaryPlayer?.name }}
              </div>
            </div>
            <div class="absolute -bottom-12 flex justify-center w-full">
              <div
                class="h-24 w-24 rounded-2xl border border-white/15 bg-black/40 p-1 shadow-lg"
              >
                <img
                  :src="mainPhotoUrl"
                  :alt="primaryPlayer?.name || 'player'"
                  class="h-full w-full rounded-xl object-cover"
                />
              </div>
            </div>
          </div>

          <div class="p-5 pt-14 space-y-5">
            <div class="space-y-2">
              <div class="flex justify-between items-end">
                <span class="text-[10px] text-ash font-bold uppercase"
                  >Compatibility</span
                >
                <span class="text-2xl font-black text-ember tracking-tighter"
                  >{{ primaryPlayer?.total_score }}%</span
                >
              </div>
              <div
                class="h-1.5 bg-black/40 rounded-full overflow-hidden border border-white/10"
              >
                <div
                  class="h-full bg-gradient-to-r from-ember to-azur transition-all duration-1000 ease-out"
                  :style="{ width: primaryPlayer?.total_score + '%' }"
                ></div>
              </div>
            </div>

            <div class="space-y-2">
              <span class="text-[10px] text-ash font-bold uppercase italic"
                >System Analysis</span
              >
              <p class="text-xs text-white/80 leading-relaxed font-medium">
                {{ displayIntro }}
              </p>
              <div class="flex flex-wrap gap-2">
                <div
                  class="rounded-full border border-white/10 bg-black/30 px-2 py-1 text-[10px] text-ash"
                >
                  打法契合 {{ formatScore(primaryPlayer?.analysis?.playstyle_match) }}%
                </div>
                <div
                  class="rounded-full border border-white/10 bg-black/30 px-2 py-1 text-[10px] text-ash"
                >
                  性格契合 {{ formatScore(primaryPlayer?.analysis?.personality_match) }}%
                </div>
                <div
                  class="rounded-full border border-white/10 bg-black/30 px-2 py-1 text-[10px] text-ash"
                >
                  关键词加成 +{{ primaryPlayer?.analysis?.bonus || 0 }}
                </div>
              </div>
              <div v-if="topTags.length" class="flex flex-wrap gap-2">
                <span
                  v-for="tag in topTags"
                  :key="tag"
                  class="rounded-full border border-ember/30 bg-ember/10 px-2 py-1 text-[10px] text-ember"
                >
                  {{ tag }}
                </span>
              </div>
              <p v-if="primaryPlayer?.msg" class="text-xs text-ember/80">
                {{ primaryPlayer?.msg }}
              </p>
            </div>
          </div>
        </div>
      </div>
      <div v-if="secondaryCandidates.length" class="mt-6 w-full max-w-sm">
        <div class="text-xs uppercase tracking-[0.3em] text-ash/70 text-center">
          苦命鸳鸯
        </div>
        <div class="mt-3 space-y-3">
          <div
            v-for="player in secondaryCandidates"
            :key="player.id"
            class="flex items-center justify-between rounded-2xl border border-white/10 bg-black/30 px-4 py-3"
          >
            <div class="flex items-center gap-3">
              <img
                :src="resolvePhoto(player)"
                :alt="player.name"
                class="h-10 w-10 rounded-xl object-cover border border-white/10"
              />
              <div>
                <div class="text-sm font-semibold text-white">
                  {{ player.name }}
                </div>
                <div class="text-[10px] text-ash">
                  {{ player.intro || "备用匹配候选" }}
                </div>
              </div>
            </div>
            <div class="text-sm font-black text-ember">
              {{ player.total_score }}%
            </div>
          </div>
        </div>
      </div>
      <p class="mt-5 text-xs text-ash/70 text-center">点击卡牌重新匹配</p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from "vue";
import axios from "axios";

const uiState = ref("input"); // 状态流：input -> shuffling -> result
const userInput = ref("");
const isFlipped = ref(false);
const matchedPlayers = ref([]);

const primaryPlayer = computed(() => matchedPlayers.value[0] || null);

const resolvePhoto = (player) => {
  if (!player) return "";
  const photo = player.photo || "";
  if (photo.startsWith("http")) return photo;
  if (photo.startsWith("/")) return photo;
  return `/players/${player.id}.jpg`;
};

const mainPhotoUrl = computed(() => resolvePhoto(primaryPlayer.value));

const topTags = computed(() => {
  return (primaryPlayer.value?.hit_tags || []).slice(0, 4);
});

const shortIntro = computed(() => {
  const player = primaryPlayer.value;
  if (!player) return "";
  if (player.msg) return player.msg;
  const play = player.analysis?.playstyle_match ?? 0;
  const person = player.analysis?.personality_match ?? 0;
  const focus = play >= person ? "打法" : "性格";
  if (player.hit_tags?.length) {
    return `关键词命中，${focus}契合更高。`;
  }
  return `${focus}契合更高，综合表现稳定。`;
});

const displayIntro = computed(() => {
  const player = primaryPlayer.value;
  if (!player) return "";
  return player.intro || shortIntro.value;
});

const secondaryCandidates = computed(() => {
  return matchedPlayers.value
    .slice(1, 3)
    .filter((player) => (player?.total_score ?? 0) >= 68);
});

const formatScore = (value) => Math.round(value ?? 0);

const startMatching = async () => {
  if (!userInput.value.trim()) return;

  uiState.value = "shuffling";
  isFlipped.value = false;
  matchedPlayer.value = null;

  try {
    // 调用本地 FastAPI 后端接口
    const response = await axios.post("http://127.0.0.1:8000/api/match", {
      text: userInput.value,
    });

    // 获取匹配评分最高的选手
    matchedPlayers.value = response.data.data || [];

    // 模拟洗牌动画时长，增强交互仪式感
    setTimeout(() => {
      uiState.value = "result";
      // 延迟触发 3D 翻牌效果
      setTimeout(() => (isFlipped.value = true), 300);
    }, 2200);
  } catch (error) {
    console.error("API Error:", error);
    alert("连接后端服务失败，请确保 FastAPI 正在运行并监听 8000 端口");
    uiState.value = "input";
  }
};

const reset = () => {
  uiState.value = "input";
  isFlipped.value = false;
  userInput.value = "";
  matchedPlayers.value = [];
};
</script>

<style>
.perspective-1000 {
  perspective: 1000px;
}
.transform-style-3d {
  transform-style: preserve-3d;
}
.backface-hidden {
  backface-visibility: hidden;
}
.rotate-y-180 {
  transform: rotateY(180deg);
}

.title-text {
  font-family: "Orbitron", "Zen Kaku Gothic New", sans-serif;
  text-shadow: 0 0 18px rgba(255, 179, 71, 0.35);
}

.bg-scanline {
  background-image: linear-gradient(
      120deg,
      rgba(255, 255, 255, 0.08) 0%,
      transparent 40%
    ),
    repeating-linear-gradient(
      180deg,
      rgba(255, 255, 255, 0.08) 0px,
      rgba(255, 255, 255, 0.08) 1px,
      transparent 1px,
      transparent 6px
    );
}

@keyframes shuffle {
  0% {
    transform: translate3d(0, 0, 0) rotate(0deg) scale(1);
    z-index: 1;
  }
  25% {
    transform: translate3d(calc(18px * var(--dir)), -18px, 0)
      rotate(calc(6deg * var(--dir))) scale(1.04);
    z-index: 8;
  }
  50% {
    transform: translate3d(calc(-20px * var(--dir)), 14px, 0)
      rotate(calc(-8deg * var(--dir))) scale(0.96);
    z-index: 4;
  }
  75% {
    transform: translate3d(calc(12px * var(--dir)), -6px, 0)
      rotate(calc(4deg * var(--dir))) scale(1.02);
    z-index: 7;
  }
  100% {
    transform: translate3d(0, 0, 0) rotate(0deg) scale(1);
    z-index: 1;
  }
}

.shuffle-card {
  animation: shuffle 1.05s infinite ease-in-out;
  animation-delay: calc(var(--i) * 0.12s);
}

@keyframes orbFloat {
  0%,
  100% {
    transform: translateY(0) scale(1);
  }
  50% {
    transform: translateY(-14px) scale(1.05);
  }
}

.animate-orb {
  animation: orbFloat 6s ease-in-out infinite;
}

.animate-orb-slow {
  animation: orbFloat 8s ease-in-out infinite;
}
</style>
